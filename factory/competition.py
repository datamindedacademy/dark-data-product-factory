"""The final: score a team's answers against the hidden right answers.

Used by .github/workflows/competition.yml (the runbook is in the organisers' oracle repo). Two jobs, two trust levels:

    run       (API key, runs team code)       factory line ... ; factory ci export-submission submission/
    rebuild   (no secrets, runs team dbt)     factory ci rebuild submission/dbt --out rebuilt/
    baseline  (organisers' key, their agents) factory ci baseline-cases <the team's new cases> --out baseline.json
    grade     (hidden answers, no team code)  factory ci check-cases ... ; factory ci score submission/ ...

Everything that crosses a job boundary is data: grade only reads JSON.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from factory import answers, paths, workspace

_CASE_YAML = re.compile(r"^benchmark/cases/[a-z_]+/[^/]+\.yaml$")
ORG_BASELINE_SCORES = paths.BENCHMARK / "org-baseline-scores.json"
MAX_TEAM_CASES = 6

# Points per component (sum = 100). Efficiency: full marks at or below the first value, zero at or
# above the second, and scaled by correctness. Calibrate on a baseline run before the day.
POINTS = {"correctness": 70, "efficiency": 15, "benchmark": 10, "governance": 5}
# Zero from three times the baseline line ($0.07 a run with Haiku 5.5, 2026-11-28). Full marks only
# at a cent, far below the baseline, so work moved out of the model keeps paying.
COST_USD = (0.01, 0.21)
DURATION_S = (180.0, 900.0)  # baseline line ~2 min on a laptop (2026-12-01), CI setup 5 s: full marks to 3 min, zero from 15
BENCHMARK_CASES = 3  # new, valid benchmark cases the baseline does not pass, needed for full marks
BASELINE_PASS = 0.99  # a case the baseline scores this or more on tells a team nothing: it does not count


def export_submission(dest: Path) -> Path | None:
    """Copy what the latest line run delivered (answers, summary, run summaries) into `dest`."""
    dest.mkdir(parents=True, exist_ok=True)
    summaries = sorted(paths.RUNS.glob("*/line_summary.json"))
    if not summaries:
        return None
    run = summaries[-1].parent
    shutil.copy(summaries[-1], dest / "line_summary.json")
    if (a := run / "workspace" / "output" / "answers.json").is_file():
        shutil.copy(a, dest / "answers.json")
    if (run / "workspace" / DBT / "dbt_project.yml").is_file():
        shutil.copytree(run / "workspace" / DBT, dest / "dbt", ignore=_NOT_SOURCE, dirs_exist_ok=True)
    for s in run.glob("*/summary.json"):
        (dest / "runs" / s.parent.name).mkdir(parents=True, exist_ok=True)
        shutil.copy(s, dest / "runs" / s.parent.name / "summary.json")
    return dest


DBT = Path("output") / "dbt"  # where the line leaves its dbt project
_NOT_SOURCE = shutil.ignore_patterns("target", "logs", "dbt_packages", "*.duckdb*", ".git")  # built, not written


def rebuild(project: Path, out: Path, timeout: int = 900) -> str:
    """Build the delivered dbt project again, in a fresh workspace with the same data, and write what
    that gives to `out`: manifest.json and dbt_answers.json (the rows of its `answers` model).
    Returns what happened. This runs the team's SQL and macros: call it where there are no secrets."""
    out.mkdir(parents=True, exist_ok=True)
    if not (project / "dbt_project.yml").is_file():
        return "no dbt project in output/dbt"
    ws = workspace.create(paths.RUNS / workspace.new_run_id("rebuild"))
    shutil.copytree(project, ws / DBT, ignore=_NOT_SOURCE)
    dbt = [str(Path(sys.executable).with_name("dbt"))]
    where = ["--project-dir", str(DBT), "--profiles-dir", str(DBT)]
    vars_path = project / "dbt_vars.json"
    if vars_path.is_file():
        where += ["--vars", vars_path.read_text()]
    try:
        build = subprocess.run([*dbt, "build", *where], cwd=ws, capture_output=True, text=True, timeout=timeout, check=False)
        (out / "rebuild.log").write_text(build.stdout[-20000:] + build.stderr[-5000:])
        if build.returncode != 0:
            return "dbt build failed (see rebuild.log)"
        shutil.copy(ws / DBT / "target" / "manifest.json", out / "manifest.json")
        show = subprocess.run([*dbt, "show", "--select", "answers", "--output", "json", "--limit", "100000", "--quiet",
                               *where], cwd=ws, capture_output=True, text=True, timeout=timeout, check=False)
        rows = json.loads(show.stdout)["show"]
    except Exception as exc:  # noqa: BLE001 - a project that does not build earns nothing, it does not stop the scoring
        return f"{type(exc).__name__}: {str(exc)[:200]}"
    found: dict[str, Any] = {}
    for r in rows:  # question, key, value: key is empty for a question with one number
        if r.get("key") in (None, ""):
            found[str(r["question"])] = r["value"]
        else:
            found.setdefault(str(r["question"]), {})[str(r["key"])] = r["value"]
    (out / "dbt_answers.json").write_text(json.dumps(found))
    return f"built, answers model has {len(rows)} rows"


def governance(rebuilt: Path | None, given: Any) -> tuple[float, str]:
    """Is the delivered data product the one the answers came from, and is it described and tested?

    Read from the organisers' own rebuild of the project (`rebuild`), not from what the team's run wrote.
    Counts the `answers` model and every model it is built on: the mean of the share with a
    description and the share of declared columns with a test (checkup's `dbt_models_with_description`
    and `dbt_column_test_coverage`), times the share of the delivered answers that the rebuilt
    `answers` model reproduces. Reads JSON only."""
    try:
        nodes = json.loads((rebuilt / "manifest.json").read_text())["nodes"]
        from_dbt = json.loads((rebuilt / "dbt_answers.json").read_text())
    except Exception:  # noqa: BLE001 - not rebuilt, or it did not build: no governance points
        return 0.0, "no dbt project in output/dbt that builds and has an answers model"
    models = {k: n for k, n in nodes.items() if n.get("resource_type") == "model"}
    todo = [k for k, n in models.items() if n.get("name") == "answers"]
    if not todo:
        return 0.0, "the dbt project has no model named answers"
    used: dict[str, Any] = {}
    while todo:  # the answers model and everything upstream of it
        k = todo.pop()
        if k in models and k not in used:
            used[k] = models[k]
            todo += (models[k].get("depends_on") or {}).get("nodes") or []
    columns = {(k, c) for k, m in used.items() for c in m.get("columns") or {}}
    tested = {(n.get("attached_node"), n.get("column_name")) for n in nodes.values() if n.get("resource_type") == "test"}
    d = sum(1 for m in used.values() if (m.get("description") or "").strip()) / len(used)
    t = len(columns & tested) / len(columns) if columns else 0.0
    same = answers.score(from_dbt, given) if isinstance(given, dict) and given else {}
    match = sum(same.values()) / len(same) if same else 0.0
    return match * (d + t) / 2, (f"{len(used)} models behind the answers: {d:.0%} described, {t:.0%} of "
                                 f"{len(columns)} declared columns tested; they reproduce {match:.0%} of the answers")


def _git_base_ref() -> str | None:
    for ref in ("origin/main", "main"):
        if subprocess.run(
            ["git", "rev-parse", "--verify", ref],
            cwd=paths.ROOT,
            capture_output=True,
            check=False,
        ).returncode == 0:
            return ref
    r = subprocess.run(
        ["git", "merge-base", "HEAD", "HEAD~1"],
        cwd=paths.ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None


def team_benchmark_case_paths() -> list[Path]:
    """YAML case files added on this branch (same filter as competition CI), for local scoring."""
    added: list[str] = []
    base = _git_base_ref()
    if base:
        r = subprocess.run(
            ["git", "diff", "--name-only", "--diff-filter=A", f"{base}...HEAD", "--", "benchmark/cases"],
            cwd=paths.ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if r.returncode == 0:
            added = [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]
    paths_out = [paths.ROOT / p for p in added if _CASE_YAML.match(p)]
    if not paths_out:
        if ORG_BASELINE_SCORES.is_file():
            return [paths.ROOT / k for k in json.loads(ORG_BASELINE_SCORES.read_text())][:MAX_TEAM_CASES]
        return []
    if len(paths_out) <= MAX_TEAM_CASES:
        return paths_out
    # Final allows six new YAMLs; keep cases the baseline still fails first.
    baseline: dict[str, float] = {}
    if ORG_BASELINE_SCORES.is_file():
        baseline = {k: float(v) for k, v in json.loads(ORG_BASELINE_SCORES.read_text()).items()}
    rel = lambda p: str(p.relative_to(paths.ROOT))  # noqa: E731
    counting = [p for p in paths_out if baseline.get(rel(p), 0.0) < BASELINE_PASS]
    rest = [p for p in paths_out if p not in counting]
    return (counting + rest)[:MAX_TEAM_CASES]


def benchmark_grade_inputs(
    cases_file: Path | None,
    baseline_file: Path | None,
) -> tuple[dict[str, Any] | None, dict[str, float] | None]:
    """Cases validity map and baseline scores for `factory score` (explicit JSON or auto-discovery)."""
    if cases_file and cases_file.is_file():
        cases = json.loads(cases_file.read_text())
        baseline = (
            json.loads(baseline_file.read_text())
            if baseline_file and baseline_file.is_file()
            else None
        )
        return cases, baseline

    case_paths = team_benchmark_case_paths()
    if not case_paths:
        return None, None

    cases = {str(p.relative_to(paths.ROOT)): valid_case(p) for p in case_paths}
    baseline: dict[str, float] | None = None
    if baseline_file and baseline_file.is_file():
        baseline = json.loads(baseline_file.read_text())
    elif ORG_BASELINE_SCORES.is_file():
        raw = json.loads(ORG_BASELINE_SCORES.read_text())
        baseline = {k: float(v) for k, v in raw.items() if k in cases}
    return cases, baseline


def valid_case(path: Path) -> tuple[bool, str]:
    """A benchmark case is valid when doing nothing scores 0 and the right answer scores 1."""
    from benchmark.core import Case, weighted
    from benchmark.harness import STAGES

    try:
        case = Case.load(path)
        stage = STAGES[case.stage]
        ws = workspace.create(paths.RUNS / workspace.new_run_id(f"case-{case.id}"))
        stage.setup(case, ws)
        nothing = weighted(stage.grade(case, ws))
        stage.oracle(case, ws)
        golden = weighted(stage.grade(case, ws))
    except Exception as exc:  # noqa: BLE001 - a broken case is an invalid case
        return False, f"{type(exc).__name__}: {str(exc)[:200]}"
    return nothing == 0 and golden >= 0.99, f"nothing={nothing:.2f} right answer={golden:.2f}"


def _scale(x: float | None, lo_hi: tuple[float, float]) -> float:
    lo, hi = lo_hi
    return 0.0 if x is None else max(0.0, min(1.0, (hi - x) / (hi - lo)))


def score(submission: Path, right: Path, duration_s: float | None = None, cost_usd: float | None = None,
          cases: dict[str, Any] | None = None, baseline: dict[str, float] | None = None,
          rebuilt: Path | None = None) -> dict[str, Any]:
    """Score one team. Reads only JSON: runs no team code."""
    given = answers.load(submission / "answers.json")
    per_q = answers.score(given, json.loads(right.read_text()))
    part = {"correctness": sum(per_q.values()) / len(per_q)}
    detail = {"correctness": ("no answers.json" if given is None else
                              ", ".join(f"{q} {s:.0%}" for q, s in per_q.items()))}

    # In the final, cost_usd is the spend of the team's final-only OpenRouter key, read by the grade
    # job: measured, outside the team's reach. Without it (practice) the cost comes from the run
    # summaries, which team code wrote. A missing cost counts as the worst cost.
    runs = [json.loads(p.read_text()) for p in sorted((submission / "runs").glob("*/summary.json"))]
    costs = [r.get("total_cost_usd") for r in runs]
    reported = sum(costs) if runs and all(c is not None for c in costs) else None
    cost = cost_usd if cost_usd is not None else reported
    part["efficiency"] = part["correctness"] * (_scale(cost, COST_USD) + _scale(duration_s, DURATION_S)) / 2
    detail["efficiency"] = (f"${cost:.2f}" if cost is not None else "cost unknown") + \
        (" (measured on the key)" if cost_usd is not None else " (from the runs)") + \
        (f", {duration_s / 60:.0f} min" if duration_s is not None else ", duration unknown") + ", scaled by correctness"

    # A case counts when it is valid and the organisers' baseline does not already pass it.
    valid = [c for c, v in (cases or {}).items() if v[0]]
    ok = sum(1 for c in valid if (baseline or {}).get(c, 0.0) < BASELINE_PASS)
    part["benchmark"] = min(ok, BENCHMARK_CASES) / BENCHMARK_CASES
    detail["benchmark"] = (f"{ok} of {len(cases or {})} new cases count (need {BENCHMARK_CASES}): {len(valid)} valid" +
                           (f", the baseline already passes {len(valid) - ok}" if baseline is not None
                            else ", baseline not run on them"))

    share, why = governance(rebuilt, given)
    part["governance"] = part["correctness"] * share
    detail["governance"] = why + ", scaled by correctness"

    points = {k: round(POINTS[k] * part[k], 1) for k in POINTS}
    return {"total": round(sum(points.values()), 1), "points": points, "max": POINTS, "detail": detail,
            "per_question": per_q, "cost_usd": cost, "reported_cost_usd": reported, "duration_s": duration_s}


def score_markdown(team: str, s: dict[str, Any]) -> str:
    lines = [f"### 🏁 `{team}` scores {s['total']:g} / 100", "", "| component | points | detail |", "|---|---:|---|"]
    lines += [f"| {k} | {s['points'][k]:g} / {s['max'][k]} | {s['detail'][k].replace('|', '/')} |" for k in s["max"]]
    return "\n".join(lines) + "\n"


def key_usage(key: str, settle_s: float = 5, tries: int = 12) -> float:
    """What an OpenRouter key has spent so far, in USD. Waits until two reads agree: usage can lag."""
    import time
    import urllib.request

    def read() -> float:
        req = urllib.request.Request("https://openrouter.ai/api/v1/key", headers={"Authorization": f"Bearer {key}"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return float(json.load(r)["data"]["usage"])

    last = read()
    for _ in range(tries):
        time.sleep(settle_s)
        now = read()
        if now == last:
            return now
        last = now
    return last
