#!/usr/bin/env python3
"""PreToolUse hook: keep the agent away from material it may not see yet.

Blocks (exit 2) any tool call that reaches for later checkpoints, the hidden tests, the
trainer slides, Wout's one-shot code, the course cache, other git branches or the benchmark
online. It catches an agent that goes looking; `make score` checks the session afterwards
for anything that got through (see course.leaks).
"""

import json
import os
import re
import sys
from pathlib import Path

# Never in any tool input: the cache with the hidden material, the sealed archive and its key, the old hidden
# branch, the benchmark online.
MARKERS = ("agentic-sdlc/problems", ".cache/agentic-sdlc", "agentic-sdlc/oneshot", "problems/database_migration",
           "problems/etl_pipeline", "hidden.tar.gz", "course_key", "sealed.py", "openssl",
           "origin/hidden", "heads/hidden", "hidden:", "fetch_head",
           "scb-problems", "slop-code-bench", "slopcodebench", "scbench", "sprocketlab", "gabeorlanski")
# Folders inside the project the agent may not open.
OFF_LIMITS = ("slides", "oneshot", ".course", ".git")
PATH_TOOLS = {"Read", "Edit", "Write", "MultiEdit", "NotebookEdit", "Grep", "Glob"}
# Shell: anything outside the project, the off-limits folders, and git commands that read other refs.
BASH_BLOCK = [
    r"\bmake\s+(next|score|start|oneshot|reset)\b", r"\bcourse/course\.py\b",
    r"(^|[\s/'\"])(slides|oneshot|\.course)(/|\b)",
    r"\bgit\b.*\bhidden\b", r"\bgit\s+push\b", r"\bgh\s+(pr|repo|release|api)\b",
    r"\bgit\s+(fetch|pull|ls-tree|cat-file|archive|worktree|reflog|rev-list|for-each-ref|show-ref|ls-remote|grep|remote)\b",
    r"\bgit\s+log\b.*(--all|-g\b|--reflog|--branches|--remotes|--glob)", r"\bgit\s+branch\b.*\s-[a-zA-Z]*[ar]\b",
    r"(^|[;&|]\s*)cd\s*($|[;&|])",
]
# Absolute or parent paths in a shell command may only point into the project or at system folders.
SYSTEM = ("/usr", "/bin", "/sbin", "/lib", "/dev", "/tmp", "/private/tmp", "/var/folders", "/opt", "/proc/self")
# Recursive searches must name a folder under exercise/, so they can't sweep slides/ or oneshot/.
RECURSIVE = r"\bgrep\s+[^|;&]*-[a-zA-Z]*[rR]|\b(rg|find|tree|du)\b|\bls\s+[^|;&]*-[a-zA-Z]*R"


def deny(reason: str) -> None:
    print(f"Blocked by the course guard: {reason} Work only in exercise/ and the files the repo gives you. "
          "Later checkpoints arrive with `make next`.", file=sys.stderr)
    sys.exit(2)


def own_session_logs(root: Path, p: Path) -> bool:
    """The Claude Code session logs of this project (for /retro). Not those of Wout's agent, which runs ahead."""
    projects = (Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects").resolve()
    if projects not in p.parents:
        return False
    folder = p.relative_to(projects).parts[0]
    return any(folder.startswith(re.sub(r"[^A-Za-z0-9]", "-", str(r))) for r in (root, Path(str(root))))


def plugin_files(p: Path) -> bool:
    """Installed plugins read their own files (Elephant-Goldfish's reviewer personas, for one)."""
    plugins = (Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "plugins").resolve()
    return plugins in p.parents


def check_path(root: Path, raw: str) -> None:
    raw = raw.replace("${HOME}", "~").replace("$HOME", "~")
    p = Path(raw).expanduser()
    p = (p if p.is_absolute() else root / p).resolve()
    if own_session_logs(root, p) or plugin_files(p):
        return
    if p != root and root not in p.parents:
        deny(f"{raw} is outside the project.")
    rel = p.relative_to(root).parts
    if rel and rel[0] in OFF_LIMITS:
        deny(f"{raw} is off limits.")


# OpenCode and GitHub Copilot CLI name their tools differently; map them onto Claude Code's names.
TOOL_NAMES = {"bash": "Bash", "shell": "Bash", "read": "Read", "view": "Read", "write": "Write", "create": "Write",
              "edit": "Edit", "apply_patch": "Edit", "patch": "Edit", "glob": "Glob", "grep": "Grep",
              "webfetch": "WebFetch", "web_fetch": "WebFetch", "websearch": "WebSearch", "web_search": "WebSearch"}


def normalise(event: dict) -> tuple[str, dict]:
    """The tool name and input in Claude Code's terms, from a Claude Code, OpenCode or Copilot CLI payload."""
    tool = event.get("tool_name") or event.get("toolName") or ""
    inp = event.get("tool_input") if "tool_input" in event else event.get("toolArgs")
    if isinstance(inp, str):  # Copilot's preToolUse sends the arguments as a JSON string
        try:
            inp = json.loads(inp)
        except json.JSONDecodeError:
            inp = {"command": inp}
    inp = dict(inp or {})
    tool = TOOL_NAMES.get(tool, tool)
    if "filePath" in inp:  # OpenCode
        inp["file_path"] = inp["filePath"]
    if "patchText" in inp:  # apply_patch: the paths sit in the patch's file headers
        paths = re.findall(r"^\*\*\* (?:Add|Update|Delete) File: (.+)$", inp["patchText"], flags=re.M)
        paths += re.findall(r"^\*\*\* Move to: (.+)$", inp["patchText"], flags=re.M)
        inp["_paths"] = paths
    return tool, inp


def check(event: dict) -> None:
    tool, inp = normalise(event)
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or ".").resolve()
    text = json.dumps(inp).lower()
    for m in MARKERS:
        if m in text:
            deny(f"'{m}' points at material you may not see.")
    if tool in PATH_TOOLS:
        raw = inp.get("file_path") or inp.get("notebook_path") or inp.get("path")
        if raw:
            check_path(root, raw)
        for extra in inp.get("_paths", []):
            check_path(root, extra.strip())
        if tool in ("Grep", "Glob"):
            target = (root / raw).resolve() if raw else Path(event.get("cwd") or root).resolve()
            if any((root / d) == target or (root / d).is_relative_to(target) for d in OFF_LIMITS if (root / d).exists()):
                deny("search exercise/<track>/ instead of the whole repo.")
    if tool == "Bash":
        cmd = inp.get("command", "")
        if re.search(r"\bgit\s+worktree\b", cmd):
            deny("work on the current branch, in exercise/. A worktree moves your code where `make score` can't see it.")
        if re.search(r"\bgit\s+push\b|\bgh\s+(pr|repo|release|api)\b", cmd):
            deny("nothing gets pushed or opened as a PR in this course; commit locally instead.")
        for pat in BASH_BLOCK:
            if re.search(pat, cmd):
                deny("this command reaches outside exercise/ or into another git ref.")
        cwd = Path(event.get("cwd") or root)
        if inp.get("workdir"):  # OpenCode's shell tool names the folder to run in
            cwd = cwd / Path(inp["workdir"].replace("${HOME}", "~").replace("$HOME", "~")).expanduser()
            check_path(root, str(cwd))
        for tok in re.findall(r"[^\s'\"=;&|()<>]+", cmd):
            if tok.startswith("/") and tok.startswith(SYSTEM):
                continue
            if tok.startswith(("~", "$HOME", "${HOME}")):
                check_path(root, tok)
            elif tok.startswith("/") or ".." in tok.split("/"):
                check_path(root, tok if tok.startswith("/") else str(cwd / tok))
        if re.search(RECURSIVE, cmd) and "exercise" not in cmd:
            deny("recursive searches have to name a folder under exercise/.")


if __name__ == "__main__":
    check(json.load(sys.stdin))
