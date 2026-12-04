---
name: checklist
description: Use before writing output/review.json. A simple check, with only the questions and output/answers.json as input — are all the questions answered, in the shape they ask for?
---

# Review checklist


## The only two things you look at

- **The questions** - and an answer format: either a bare number,
  or a map of names to numbers (and which names). Read them from `input/spec.json`'s `questions`.
- **`output/answers.json`** — implement's answer per question.

## The checklist

First check `input/spec.json`'s `status`. Use `needs_clarification` or `infeasible` only when the
data cannot answer the request: if intake set one of those, it already decided no question can be
answered, so approve without checking `answers.json` further. Only when `status` is `ready` do the
checks below apply, one question at a time.

- [ ] Every question is answered
- [ ] Every answer is based on the data
- [ ] The format of the answer makes sense based on the question type

## Writing findings

Write one finding per question that fails a box above, as an entry in `output/review.json`'s
`findings` list, in the shape `factory/contracts.py`'s `Finding` defines:

```json
{"question": "<Q1, Q2, ...>", "severity": "blocker" | "major" | "minor",
 "message": "<what is wrong, and with which question>", "stage": "implement"}
```

- `question`: the id from `input/spec.json` (`Q1`, `Q2`, ...) that the finding is about.
- `severity`: `blocker` when a question has no answer at all or the answer isn't a number;
  `major` when the answer is there but missing part of the shape asked for (a map missing a
  name); `minor` for anything smaller.
- `message`: describe the question by what it asks, not only by its id, and say exactly what is
  missing or malformed, so implement does not have to guess which answer you mean.
- `stage`: always `"implement"` here — a missing or malformed answer is implement's to fix, not
  intake's. (You already approved on `status` alone when the spec itself was the problem.)

Good: `{"question": "Q3", "severity": "blocker", "message": "No answer for 'how many hours was \
each parking full in 2025', expected a map with one key per parking.", "stage": "implement"}`

Good: `{"question": "Q5", "severity": "major", "message": "The answer about average Saturday \
occupancy is missing the parking 'Sint-Jacob'.", "stage": "implement"}`

## When every box passes

Set `"verdict": "approve"`, leave `findings` empty, and say so in `summary` (for example: "Every
question has an answer, in the shape it was asked for."). Only write `request_changes` when at
least one question fails a box above.
