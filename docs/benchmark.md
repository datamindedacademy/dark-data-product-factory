# The benchmark

```bash
factory bench run <station> [--case <id>] [--repeats 3] [--agent agents/<x>] [--label v2]
factory bench run <station> --oracle      # grade the right answers: always 1.0
factory bench report [<station>]          # every recorded run, best first
factory bench compare <station>           # the last two runs, case by case: more than noise?
factory bench check benchmark/cases/<station>/<case>.yaml   # is my case valid?
```

`<station>` is `intake`, `implement` or `review`. Use `line` in its place to send a question through
all the stations; it isn't an agent of its own.

Each run creates `runs/bench-<time>-<station>-<label>/<case>-r<n>/` with the workspace, the task,
the trace and `summary.json` with every grade. With Phoenix running, every run is also a trace at
http://localhost:6006, one session per benchmark run.

## A case

The simplest case is a line case, written like a task in the agent-evaluation course: a question,
the answer in words, and a grading block. It runs the question through the whole line, the way the
final does.

```yaml
# benchmark/cases/line/line-01-gemeentestraat.yaml
id: line-01-gemeentestraat
stage: line
question: Hoeveel fietsers passeren er op een gewone werkdag in 2025 tussen 7 en 19 uur in de Gemeentestraat?
answer: 970 per working day. The counter in the Gemeentestraat has many gaps.
grading:
  type: number
  value: 970              # or values: {Redingen: 1484, Sint-Maartensdal: 1392} for several numbers
```

Only `type: number`: the factory grades numbers. `tolerance` is relative, 0.005 by default (as in
the final), not absolute as in the course.

A station case grades one agent and names its input files:

```yaml
id: review-03-capacity
stage: review
description: Occupancy uses today's capacity, not the capacity of that day.
input:                                   # what goes into the workspace
  issue: products/parkeren/issue.md
  spec: products/parkeren/spec.json
  work: fixtures/review/capacity         # answers.json and the code under review
expected:                                # what the grader checks
  verdict: request_changes
  defects:
    - {id: capacity, any: [parking_capaciteit, capacity, geldig_vanaf, "500"]}
```

Paths resolve next to the case file first, then in `benchmark/`. Keep the files your own cases need
next to them under `benchmark/cases/`: that folder is what the final takes from your fork.

| Station | Input | Graded on (weight) |
|---|---|---|
| intake | a request | the status: ready, needs clarification or infeasible (2); every question in the spec (1); each rule the spec must mention (1 each) |
| implement | a request and a spec of its questions | per question, the share of values within 0.5% of the right answer (1 each) |
| review | a request, a spec, answers and the code | the verdict (2); each planted bug named in a finding (1 each) |
| line | a question | the number, within the tolerance; a map scores the share of its values that are right |

An intake case needs no spec of its own: the right answer is built from `status`, `questions` and
`mentions`.

**The specs don't give the rules away.** The specs of `fietsers` and `buurten` say which data and
which question, not how the city counts: your agents have to bring that from the interviews. The
parking request is the worked example: `products/parkeren/spec.json` and the review fixtures show
the parking rules in full, so you can see what a good spec and a good analysis look like.

A case is **valid** when doing nothing scores 0 and the right answer scores 1: `factory bench check`
tests that, and `pytest` tests it for every case. The final counts your new cases that are valid
and that the baseline agents don't already pass: a case the untouched baseline gets right tells you
nothing about your changes. Such a case can still be worth keeping, a clean control or a request
the data can't answer for example, because it catches a change that breaks what worked. It just
doesn't count towards the 10 points.

## Writing your own cases

Good cases come from failures you saw in the traces, and from rules in the interviews. Start with a
line case: it needs no other files.

**Where to find them**
- **The videos.** Watch each one with the data open. Every time someone says "we count it like
  this", write it down: that is a rule. [interviews.md](interviews.md) lists the topics per video.
  For each rule, write a question whose number changes when the rule is ignored.
- **The practice requests.** Change one thing: another street, neighbourhood, parking, year or time
  window. Same rule, new question: did the agent learn the rule, or the case?
- **The traces.** A run that lost points shows a mistake. Turn it into a case so you notice when it
  comes back.
- **The data.** Odd rows (a gap, a code that looks wrong, a value that never changes) are often
  what a rule in the videos is about.
- **The final's style.** Residents ask in Dutch, in their own words, often with two rules in one
  question. Write some cases like that.

Each agent's README (`agents/<station>/README.md`) has ideas for cases for that station.

**A line case** (10 minutes)
1. Pick a rule, and a question it changes: another street, neighbourhood or parking than the
   practice requests.
2. Work out the right number yourself, with SQL on `data/raw/` (`duckdb`, or the agents' `run_sql`).
   Check it on a few rows by hand. A right answer can't be 0: doing nothing also scores 0.
3. Write `benchmark/cases/line/<id>.yaml` like the example above.
4. `factory bench check benchmark/cases/line/<id>.yaml`, then `factory bench run line --case <id>`.

**An intake case** (10 minutes): a request in `issue.md` next to the case, and in the YAML the
status you expect, the question ids, and words the spec must mention for each rule
(`mentions: [{id: gap, any: [gap, missing hour]}]`). Copy `cases/intake/intake-03-buurten.yaml`.

**A review case** (20 minutes)
1. Copy `fixtures/review/clean/` to a folder next to your case, and plant one mistake in
   `analysis.py`.
2. Make `answers.json` match the mistake. From the repository root:
   `mkdir -p /tmp/try && cp -r data/raw /tmp/try/data && (cd /tmp/try && $OLDPWD/.venv/bin/python $OLDPWD/<folder>/analysis.py)`,
   then copy `/tmp/try/output/answers.json` into your folder.
3. Copy `cases/review/review-02-utc.yaml`: `work` is your folder, `defects` the words a finding must use.

**An implement case**: a request and a spec of its questions, plus the right `answers.json`. Most
work; a line case tests the same answers through the whole line.

Tips:
- **Same rule, new question.** Another table or street with the same trap tells you whether the
  agent learnt the rule or the case.
- **Clean controls.** For every "find the bug" case, have a clean one. Otherwise an agent that
  always requests changes wins.

## The whole line

Station cases grade one agent on clean inputs. The final grades the whole line on one request.
Practise that on a public request:

```bash
factory line --issue benchmark/products/buurten/issue.md
factory score                 # the latest line run; or factory score runs/<a line run>
make ask                      # interactive custom question (scripts/ask.sh)
```

## Keyword graders

The intake and review graders look for words. An agent can name the bug in words the list doesn't
have, or use a word without understanding. Read the `detail` of a low grade before you believe it.

## Noise, cost and repeats

Agents are not deterministic. One run tells you almost nothing: use `--repeats 3` and look at the
spread before you call something better. Watch cost and turns next to the score.
