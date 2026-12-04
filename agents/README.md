# Agents

One folder per station. `agents/line.yaml` lists the stations the line runs and how many rework
rounds it allows. The final runs this folder from your fork.

![The line: a request goes through intake, implement and review, with a rework loop from review back to implement](../docs/line.svg)

Each station's README shows what it reads and writes: [intake](intake/README.md),
[implement](implement/README.md), [review](review/README.md).

## How to work

Start with one agent, the one that loses the most points, and change it where it is.

![One round: write a case, score the agent, read the trace, change one thing, score again and compare](../docs/loop.svg)

1. **Benchmark.** Add a case of your own in `benchmark/cases/<station>/`, then score the agent as
   it is: `factory bench run implement --label baseline --repeats 3`
2. **Traces.** Open the runs that lost points in Phoenix until you know what went wrong.
   [Reading a trace](#reading-a-trace-in-phoenix) says how.
3. **Context.** Change one thing: the instructions, a skill or a tool.
4. **Repeat.** Run the benchmark again with a new label (`--label rules`), then
   `factory bench compare implement` puts the last two runs side by side and says, case by case,
   whether the difference is more than noise. Commit the change if the score went up. If it didn't, throw
   it away: *Discard Changes* in the Source Control panel, or `git restore agents/implement`.

When the agent stops improving, take the next one.

**Practice priming.** Intake may pre-write specs for known practice products before the model runs.
Implement answers from `data/` only (no reference scripts or answer priming). For intake without
priming, set `FACTORY_NO_PRIME=1` on the same command line.

**Benchmark points on a practice line run.** Add cases under `benchmark/cases/`, record organisers'
baseline scores in `benchmark/org-baseline-scores.json` (via `factory ci baseline-cases` on new YAMLs),
then run plain `factory score` — it discovers your added case files and uses that baseline file
when `--cases` / `--baseline` are omitted.

## One round, start to finish

Here is one round on intake, with a rule that's already public: the parking example in
`benchmark/products/parkeren/spec.json` says a parking is full at 95% occupancy or more. Does
intake know that for another parking? It takes about ten minutes and a few cents.

**1. Write a case.** A request, and what the spec has to say about it. Two files:

`benchmark/cases/intake/heilig-hart/issue.md`

````markdown
---
title: "Staat de Heilig Hart vaak vol?"
requested_by: An, werkt in het ziekenhuis
---

Ik parkeer elke dag in de Heilig Hart. Collega's zeggen dat die altijd vol staat. Klopt dat?

## Questions

- **Q1** Hoeveel uren stond de Heilig Hart vol in 2025?

## Answers

```json
{"Q1": 0}
```
````

`benchmark/cases/intake/intake-06-heilig-hart.yaml`

```yaml
id: intake-06-heilig-hart
stage: intake
description: Full is 95% or more, on another parking than the practice request.
input:
  issue: heilig-hart/issue.md
expected:
  status: ready
  questions: [Q1]
  mentions:
    - {id: full, any: ["95%", "0.95", "95 %"]}
```

**2. Check the case, then score the agent on it.**

```bash
factory bench check benchmark/cases/intake/intake-06-heilig-hart.yaml
factory bench run intake --case intake-06 --repeats 3 --label baseline
```

The check has to say `valid`. The run prints the score and, below the table, every grade that
lost points:

```
│ intake-06-heilig-hart │ 0.750 │ 0.000   │ 3    │
  intake-06-heilig-hart        full               0.00  mentions one of ['95%', '0.95', '95 %']
intake · baseline · score 0.750 · $0.02 · 7.7 turns/run · 23.7s/run
```

All three runs lost the `full` grade: the spec never mentions 95%.

**3. Look at what the agent did.** Open Phoenix, project `factory`, tab *Sessions*, and the session
`bench-<time>-intake-baseline`. Open one of its three traces. In the first model call you can read
the instructions the agent got, and they say nothing about when a parking is full. In its last
call it writes the spec with "full" as zero free places. So the model never saw the rule.
([Reading a trace](#reading-a-trace-in-phoenix) has the clicks.)

**4. Change one thing.** Add the rule at the bottom of `agents/intake/instructions.md`:

```
The city's rules:
- A parking is full when its occupancy is 95% or more, not only at 100%.
```

**5. Score again and compare.**

```bash
factory bench run intake --case intake-06 --repeats 3 --label rules
factory bench compare intake
```

```
│ intake-06-heilig-hart │ 0.75 ± 0.00 (3x)      │ 1.00 ± 0.00 (3x)    │ better │
     score: 0.750 -> 1.000 (the 1 cases both runs have)
```

`better` without a question mark means the difference is more than the spread of the repeats.

**6. Keep it or throw it away.** Better: commit the case and the change. Not better: discard the
change, keep the case, and try something else. Before you move on, run all the intake cases once
(`factory bench run intake --repeats 3`) to see that the new rule didn't break another case.

Then the next rule. The ones that matter aren't in the repository: they're in the videos.

## Reading a trace in Phoenix

A trace is everything one agent did in one run: each call to the model, each tool call, and what
came back.

1. **Open Phoenix.** In a Codespace it's already running: it starts in its own terminal when the
   Codespace opens. Open the *Ports* tab (next to *Terminal*), find the row *Phoenix (6006)* and
   click the globe icon. If the page gives a 502, Phoenix isn't running yet: run
   `make phoenix` in a new terminal, then reload. On a laptop,
   run `make phoenix` in a second terminal and go to http://localhost:6006.
2. **Open the project `factory`.** Every run you start ends up here.
3. **Find your run under *Sessions*.** One session is one `factory bench run` or one `factory line`,
   named like its folder under `runs/` (for example `bench-<time>-intake-rules`). Click it to get
   its traces, one per agent run.

   ![The Sessions tab of the factory project, with one benchmark run as a session](../docs/img/phoenix-sessions.png)

4. **Open a trace of a case that lost points.** `factory bench report intake` tells you which
   cases those are. On the left you get every step in the order it happened: the calls to the
   model are named `OpenRouter.ainvoke`, the tool calls have the tool's name (`run_sql`, `shell`,
   `read_file`). Click a step to read on the right what went in and what came out. The top one,
   `Agent.arun`, shows the task and the final answer. Scroll down there to *Metadata* to see which
   `case` and `repeat` (benchmark) or `stage` and `round` (line) this trace is.

   ![An open trace: the steps of one intake run on the left, the input of the selected step on the right](../docs/img/phoenix-trace.png)

   Phoenix shows a cost of $0, because it doesn't know the prices. The real cost is in the
   benchmark output and in `summary.json`.
5. **Look for the first step that goes wrong.** These are the usual ones:
   - The model never saw the rule. It isn't in the instructions or in a skill it loaded.
   - It saw the rule and ignored it. Say it more plainly, or move it into a tool or a dbt model.
   - Many tool calls go to finding out what the tables look like. Put that in a skill or a tool.
   - The run stops halfway. It hit `max_tool_calls`.

The same trace is in `runs/<run>/<case>-r<n>/trace.jsonl` if Phoenix isn't running, and
`summary.json` next to it has the grades, the cost and the number of turns.

## What an agent is

```
agents/<station>/
  agent.py           TASK (the message the agent gets) and build(workspace) -> an Agno agent
  instructions.md    who the agent is and how it works
  README.md          what the station is responsible for, and hints
```

Every baseline starts from the same base agent:

```python
from factory.agent import base_agent

TASK = "Answer the questions in input/spec.json ..."

def build(workspace):
    return base_agent(workspace, instructions=(HERE / "instructions.md").read_text())
```

Each `agent.py` has the levers in it, commented out: a skill, a tool (with a working example for
that station), reasoning. Uncomment one, run the benchmark, keep it if
the score goes up.

The base agent can read and write files, run shell commands (Python with duckdb and pandas) and
query the CSV files with SQL (`run_sql`), all inside its workspace. Its keyword arguments are your
levers:

```python
base_agent(
    workspace,
    instructions="...",                       # more context: the city's rules, a checklist, examples
    skills=[HERE / "skills" / "leuven"],    # folders with a SKILL.md, loaded when the agent needs them
    tools=[my_function],                      # Python functions, Agno toolkits, an MCP server
    effort="low",                             # reasoning before answering: low, medium or high
    max_tool_calls=40,
)
```

- **A skill** is a folder with a `SKILL.md` that starts with `name` and `description` front matter.
- **An MCP server** also goes in `tools`. It's worth it for something that already exists as a
  server, like documentation; `agents/implement/agent.py` has an example. For the city's rules a
  skill or a Python function does the same with less to run.
- **Reasoning** shows up in the traces (Phoenix and `trace.jsonl`), and costs tokens.
- You can also build the Agno agent yourself in `build()`: the runner only needs `.arun(TASK)`.

Every agent gets a hook that refuses tool calls outside its workspace. Python packages are those in
`pyproject.toml`: the final installs the organisers' lock file, not yours.

## Tokens or tools

Each README lists **steps to try**: they need a text editor and, from the tools on, a few lines of
Python. Start there if this is new to you. Each also has a **challenge**, for teams that have built
agents before: move work the model does on every run into something that runs without it (dbt,
duckdb, checkup, your own code). The challenges say what to reach and how it is measured, not how
to build it. `dbt` and `checkup` are on the PATH of the agents' shell; `duckdb` is a Python package.

## Adding a station

Add a folder with an `agent.py` and list it in `agents/line.yaml`:

- **before `implement`** it runs once, in order. For example a data explorer that writes notes to
  `input/` for implement.
- **after `implement`** it is a checker, like review. It runs side by side with the other checkers
  and writes `output/<name>.json` in the review format (`factory schema review`). Its findings go
  back to implement.

A station costs money and minutes on every run. Add one when the benchmark says it pays off.

## Other agents worth trying

On the line, where they count in the final:

- A second checker that recomputes one answer by another route, or only runs `dbt build` and
  reports the tests that fail. It can catch what review misses, and the second kind needs no model.
- An explorer before implement that writes down what it found in the data (gaps in a counter, a
  code that changed between years), so implement doesn't have to find it again.

Off the line, as help for your team. These never run in the final, so they cost nothing there:

- A trace reader. After every benchmark run, or on a schedule, it reads the `trace.jsonl` of the
  runs that lost points (or the same traces in Phoenix) and proposes one change to an agent's
  instructions. You decide whether to try it, and the benchmark decides whether it stays.
- A case writer that takes one rule from your notes and drafts a benchmark case for it. Check the
  number yourself before you trust the case.
- A note taker that turns an interview transcript into the rules file your skill is built from.
- A mutation tester for your dbt project. It plants one small bug at a time in a model (a
  `LEFT JOIN` becomes an `INNER JOIN`, `sum` becomes `avg`, a `WHERE` loses a condition), runs
  `dbt build`, and lists the bugs no test noticed. The governance score counts how many columns
  behind the answers have a test; this tells you whether those tests would catch a wrong rule.
  [dbt-saboteur](https://github.com/johnmikel/dbt-saboteur) does it, but it's a young Go tool that
  isn't installed, and it won't be in the final. The Codespace has Go, so
  `go install github.com/johnmikel/dbt-saboteur@latest` gets it. A home-made one is a short script: change one thing in a copy of a model, build, see
  whether a test fails, put it back.

opencode can play all three if you give it a prompt file per job. The rule about a human in the
loop is only about the final: what you build with before the freeze is up to you.
