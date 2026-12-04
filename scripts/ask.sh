#!/usr/bin/env bash
# Interactive one-question run: build issue.md, factory line, print answers.json.
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || {
  echo "ask.sh: run from inside the factory git repository." >&2
  exit 1
}
cd "$ROOT"

if [[ -x .venv/bin/factory ]]; then
  FACTORY=".venv/bin/factory"
elif command -v factory >/dev/null 2>&1; then
  FACTORY="factory"
else
  echo "ask.sh: factory not found (run make install?)." >&2
  exit 1
fi

if [[ -z "${LLM_API_KEY:-}" ]]; then
  echo "ask.sh: set LLM_API_KEY (OpenRouter) before running the line." >&2
  exit 1
fi

read -r -p "Question (Q1): " QUESTION
while [[ -z "${QUESTION// }" ]]; do
  read -r -p "Question (Q1): " QUESTION
done

read -r -p "Title [custom question]: " TITLE
TITLE="${TITLE:-custom question}"

read -r -p "Requested by [manual test]: " REQUESTED_BY
REQUESTED_BY="${REQUESTED_BY:-manual test}"

read -r -p "Skip practice priming? [y/N]: " NO_PRIME
if [[ "${NO_PRIME,,}" == "y" ]]; then
  export FACTORY_NO_PRIME=1
  echo ""
  echo "Note: without priming the agents must discover rules themselves (more turns and credits)."
  echo "      For quick checks on meldingen/Telraam/parking practice questions, answer N here."
  echo ""
fi

mkdir -p factory-out
STAMP="$(date +%Y%m%d-%H%M%S)"
ISSUE_FILE="factory-out/ask-${STAMP}.md"

# Body repeats the question so intake has context (same shape as line benchmark requests).
cat >"$ISSUE_FILE" <<EOF
---
title: "${TITLE//\"/\\\"}"
requested_by: "${REQUESTED_BY//\"/\\\"}"
---

${QUESTION}

## Questions

- **Q1** ${QUESTION}

## Answers

Write the answers in this format. Don't round the numbers.

\`\`\`json
{"Q1": 0}
\`\`\`
EOF

echo "Issue: $ISSUE_FILE"
echo "Running the line (costs API credits)..."
set +e
OUTPUT="$("$FACTORY" line --issue "$ISSUE_FILE" 2>&1)"
LINE_EXIT=$?
set -e
printf '%s\n' "$OUTPUT"

ANSWERS="$(printf '%s\n' "$OUTPUT" | sed -n 's/^answers: //p' | tail -1)"
SUMMARY="$(ls -t runs/*/line_summary.json 2>/dev/null | head -1 || true)"
if [[ -n "$SUMMARY" && -f "$SUMMARY" ]]; then
  echo ""
  echo "=== line summary ==="
  if command -v python3 >/dev/null 2>&1; then
    ASK_LINE_SUMMARY="$SUMMARY" python3 <<'PY'
import json
import os
from pathlib import Path
s = json.loads(Path(os.environ["ASK_LINE_SUMMARY"]).read_text())
print("outcome:", s.get("outcome"))
for f in s.get("open_findings") or []:
    print(f)
PY
  else
    cat "$SUMMARY"
  fi
fi

if [[ -n "$ANSWERS" && -f "$ANSWERS" ]]; then
  echo ""
  echo "=== answers.json ==="
  if command -v python3 >/dev/null 2>&1; then
    python3 -m json.tool "$ANSWERS"
  else
    cat "$ANSWERS"
  fi
elif [[ -n "$SUMMARY" && -f "$SUMMARY" ]]; then
  echo ""
  echo "No answers.json on disk."
  echo "Try again with priming (N on skip prompt):"
  echo "  $FACTORY line --issue $ISSUE_FILE"
  echo "Or fix agents and re-run: $FACTORY line --issue $ISSUE_FILE"
fi

exit "$LINE_EXIT"