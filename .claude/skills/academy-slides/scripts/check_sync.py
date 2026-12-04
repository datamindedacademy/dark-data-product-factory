"""Check that a module's slides.md matches its outline.md.

Usage: python3 -I check_sync.py <module_dir>

Every `## N. ...` slide in the outline must appear in slides.md as one slide with
`outline: N` in its frontmatter, in the same order, with the outline's **Title** as
its `# ` heading. Exits 1 and lists the differences when they don't match.
"""
import re
import sys
from pathlib import Path

module = Path(sys.argv[1])
outline = (module / "outline.md").read_text()
deck = (module / "slides.md").read_text()

# Outline: number and title per slide
expected = []
for block in re.split(r"^## ", outline, flags=re.M)[1:]:
    m = re.match(r"(\d+)\.", block)
    if not m:
        continue
    title = re.search(r"^- \*\*Title\*\*: (.+)$", block, flags=re.M)
    kind = re.search(r"^- \*\*Type\*\*: (.+)$", block, flags=re.M)
    first_line = block.splitlines()[0]
    name = title.group(1).strip() if title else re.sub(r"^\d+\.\s*|\s*`\[added\]`", "", first_line).strip()
    if name.lower() == "none":  # slide deliberately has no title
        name = ""
    expected.append((int(m.group(1)), name, kind.group(1).strip() if kind else ""))

# Deck: split on frontmatter blocks, read outline number and first H1
actual = []
# Drop code blocks first: they can contain `---` lines and `# ` comments
deck = re.sub(r"^```.*?^```", "", deck, flags=re.M | re.S)
parts = re.split(r"^---\n(.*?)\n---\n", deck, flags=re.M | re.S)
# parts = [before, fm1, body1, fm2, body2, ...]
missing = []
for fm, body in zip(parts[1::2], parts[2::2]):
    src = re.search(r"^src: (.+)$", fm, flags=re.M)
    if src:  # slide imported from another file: its heading lives there
        page = module / src.group(1).strip()
        if not page.exists():
            missing.append(src.group(1).strip())
            num = re.search(r"^outline: (\d+)$", fm, flags=re.M)
            actual.append((int(num.group(1)) if num else None, None))  # None: no title to check
            continue
        sub = re.split(r"^---\n(.*?)\n---\n", page.read_text(), maxsplit=1, flags=re.M | re.S)
        fm, body = fm + "\n" + (sub[1] if len(sub) > 1 else ""), sub[-1]
    num = re.search(r"^outline: (\d+)$", fm, flags=re.M)
    h1 = re.search(r"^# (.+)$", body, flags=re.M)
    actual.append((int(num.group(1)) if num else None, re.sub(r"<[^>]+>", "", h1.group(1)).strip() if h1 else ""))

errors = [f"Missing page: {p}" for p in missing]
if [n for n, _, _ in expected] != list(range(1, len(expected) + 1)):
    errors.append(f"Outline numbering is not 1..{len(expected)}: {[n for n, _, _ in expected]}")
if len(actual) != len(expected):
    errors.append(f"Outline has {len(expected)} slides, slides.md has {len(actual)}")
for i, (num, h1) in enumerate(actual):
    if num is None:
        errors.append(f"Deck slide {i + 1} ('{h1}') has no `outline:` key")
        continue
    if i < len(expected) and num != expected[i][0]:
        errors.append(f"Deck slide {i + 1} has outline: {num}, expected {expected[i][0]}")
    match = next((e for e in expected if e[0] == num), None)
    if match and h1 is not None and match[2] not in ("Section divider", "Cover") and match[1] != h1:
        errors.append(f"Slide {num}: title differs\n    outline: {match[1]}\n    deck:    {h1}")

if errors:
    print("OUT OF SYNC")
    print("\n".join(f"- {e}" for e in errors))
    sys.exit(1)
print(f"In sync: {len(expected)} slides")
