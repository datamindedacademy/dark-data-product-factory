# Capstone

When the capstone ends, the organisers open a request nobody has seen and run every team's
factory on it in the same CI pipeline. Nobody can help their agents at that point, and the
leaderboard comes out of an automated benchmark.

You don't start from zero. Intake, implement and review each have a baseline agent that works and
is plain on purpose, and there's a benchmark with cases for all of them. Teams are 2 to 4 people.
Each team forks the repository and owns `agents/` and `benchmark/cases/` in its fork.

## How you work

Take one agent through this loop before you touch the next:

![One round: write a case, score the agent, read the trace, change one thing, score again and compare](loop.svg)

1. Write a few benchmark cases for the agent and score it as it is.
2. Read the traces of the cases that lost points until you know what went wrong.
3. Change one thing in its context: the instructions, a skill or a tool.
4. Run the benchmark again. Keep the change if the score went up, and undo it if it didn't.

The whole team starts on the same agent, so that everyone has been round the loop once. After that
you split up over the other agents, or add a station of your own; which one comes next is your
call. The commands are in [agents/README.md](../agents/README.md).

## Two ways through

How far you take the loop depends on what you've done before. A mixed team can do both at once,
with one half writing rules and cases while the other builds tools on top of them.

### First time with a terminal

You can get a long way by editing text files. Each step below is a file to edit or a command to
copy, and in VS Code **Terminal > Run Task** will run the commands for you (look for the tasks that
start with `Factory:`).

1. **Open a Codespace** on your fork (the green *Code* button, tab *Codespaces*) and wait for
   `Setup done.` in the terminal.
2. **Score the baseline.** Type `factory bench run intake --repeats 3`. Write the score down.
3. **Watch one [video](https://drive.google.com/drive/folders/1leBGKSYqUAYjqGTjc4boun9yTOA5HH-t)** with the data open next to it: open `explore.sql` and press
   Ctrl+Enter in a query to see a table ([Look at the data](../data/README.md#look-at-the-data)).
   Every time someone says "we count it like this", write the rule down in a sentence of your own.
4. **Give the agent the rules.** Open `agents/intake/instructions.md` and add your sentences at the
   bottom. It is a plain text file: no code.
5. **Score again**: `factory bench run intake --repeats 3 --label rules`, then `factory bench compare intake`.
   Higher: keep it. Lower: read the trace of a case that lost points in Phoenix and change the
   sentence. [Reading a trace](../agents/README.md#reading-a-trace-in-phoenix) shows you how.
6. **Write a case.** Copy `benchmark/cases/line/line-01-gemeentestraat.yaml`, change the id, the
   question and the number, and check it: `factory bench check benchmark/cases/line/<your file>`.
   For the number you need one SQL query: ask opencode (Ctrl+Esc) to write it, then run it in
   `explore.sql` and check a few rows yourself.
7. **Do the same for implement**, with the same rules in `agents/implement/instructions.md`. Then
   run the whole line: `factory line --issue benchmark/products/fietsers/issue.md` and
   `factory score`, which scores the run you just did.
8. **Next steps**, when the instructions get long: each agent's README lists them, cheapest first.
9. **Hand in**, before the freeze. In the *Source Control* panel on the left: type a message, press
   *Commit*, then *Sync Changes*. On GitHub, open your fork, press *Contribute > Open pull
   request*, and give it your team name in capitals as the title. Do this once well before the freeze, so
   you know it works. Later commits you sync are added to the same pull request.

Stuck on a command or an error? Ask opencode, or a facilitator. Don't lose an hour to tooling.

### Built agents before

On every run the baseline pays the model to find out the same things again: how the CSV files are
built, how the city counts, whether the answers hold. Your challenge is to get the same right
answers while the model does as little of that work as possible.

Some places to look:

- Put the city's rules in tested dbt models, in a project you commit under `agents/`. An agent
  that selects from a model doesn't rewrite the rule, so it can't get it wrong.
- `dbt build` runs the tests and `checkup run` measures descriptions and test coverage. A reviewer
  that reads their output needs few turns, maybe none.
- A lot of turns go to exploring. One tool that returns the tables, the columns and the
  definitions that exist replaces them.
- The runner only needs `.arun(TASK)`, so a station can be plain code. How much of it still calls
  the model is up to you.

`dbt` (with `dbt-duckdb`), `duckdb` and `checkup` (with `checkup-dbt`) are installed, in the final
too. So is MetricFlow (`mf`), if you want to try metrics on a semantic model, though it earns no
points by itself. Nothing is set up for you. Where the project lives, how it gets into the
workspace and which station runs it are yours to design, and you measure it like any other change:
score, dollars and turns in `factory bench report`. Cost scores zero at $0.21 a run and full marks
at $0.01; the baseline line costs about $0.04.

## What the final scores

1. **Are the answers right?** (70 points) Each question has one right answer, a number or a small
   table. Within 0.5% counts as right. That takes the city's rules (which counter hours count,
   local time, which residents Statbel misses) and avoiding the classic mistakes (a missing day
   counted as zero, the wrong period, a sector code that changed).
2. **What did it cost?** (15 points) Dollars and minutes for the whole line, counted only as far as
   the answers are right.
3. **Is your own benchmark sound?** (10 points) Three new cases that score 0 when the agent does
   nothing and 1 for the right answer, and that the baseline agents don't already pass. A case
   about a rule from the videos does that, because the baseline doesn't know the rules.
4. **Can the city maintain what it delivers?** (5 points) The city's data team works with data
   products in dbt, and its standard is described models and tested columns. Does your line leave
   a dbt project behind in `output/dbt/` that meets it, and do the answers come out of it? The
   [contract](#the-dbt-project-your-line-delivers) is below.

Two more things earn no points of their own and still decide the first 70. Nobody answers
questions during the final, so a factory that stops on an ambiguous request scores nothing. The
final also asks about things the practice requests hardly touch, which means a factory that has
memorised three known requests won't get far; it has to know how the city's data works.

**The jury.** On top of the 100 points, the facilitators give up to 10. They score each team
from 1 to 5 on three things during its story: is the idea one no other team had, did it change
how the line works and not only the instructions, and can the team show what it did with a number
or a trace. The 15 is scaled to 10, so the total is out of 110. The Most Original Factory award
goes to the team with the highest score on the first of the three.

### The formula

In `factory/competition.py`, tested in `tests/test_line.py`.

| Component | Points | How it is measured |
|---|---:|---|
| Correctness | 70 | Per question, the share of its values within 0.5% of the right answer; the mean over the questions |
| Efficiency | 15 | Correctness × the mean of a cost score and a time score, linear between full marks and zero (`COST_USD`, `DURATION_S`). Time from GitHub, cost from the team's own OpenRouter key |
| Own benchmark | 10 | New cases under `benchmark/cases/` that are valid (doing nothing scores 0, the right answer scores 1) and that the organisers' baseline agents score below 0.99 on in one run; 3 = full marks |
| Governance | 5 | Correctness × the share of your answers the rebuilt `answers` model reproduces × the mean of two shares over the models behind `answers`: models with a description, and declared columns with a test. No dbt project: 0 |

Ties: lower cost, then shorter duration.

### The dbt project your line delivers

The organisers don't trust the files your run leaves behind. They take the project from
`output/dbt/` and build it again themselves, in a fresh workspace with the same `data/` folder:

```bash
dbt build --project-dir output/dbt --profiles-dir output/dbt   # run from the workspace folder
```

For the governance points the project has to do three things.

- **Build that way.** `profiles.yml` is in the project folder, and paths to the CSV files are
  relative to the workspace (`data/weer.csv`). A failing test fails the build.
- **Have a model named `answers`** with one row per number: `question` (`Q1`), `key` (the key in
  the answer format, empty for a question with one number) and `value`. Your `answers.json` has to
  hold the same numbers, within 0.5%.
- **Describe and test what `answers` is built on.** Only `answers` and the models upstream of it
  count. A described model that the answers don't use earns nothing.

`factory score` does the same rebuild on your practice run and tells you what it found.
`checkup run` shows the description and test shares for the whole project
(`dbt_models_with_description`, `dbt_column_test_coverage`).

## Schedule

| When | Block | You do |
|---|---|---|
| Start | **Kick-off** | Fork and open a Codespace. Demo of the line. The six interview videos are [here](https://drive.google.com/drive/folders/1leBGKSYqUAYjqGTjc4boun9yTOA5HH-t), and [interviews.md](interviews.md) has who is who. |
| First half | **One agent, the whole loop** | Pick the agent with the most points to win. Benchmark, traces, context, repeat. |
| Second half | **More agents** | The same loop on other agents, or a new station. Now and then, run the whole line on a practice request and score it. |
| End | **Freeze** | Open a pull request from your fork to the organisers' repository. Title: your team name in capitals. Its head commit is what runs. |
| End | **Final** (45') | The organisers open the request and start the pipeline for every team. You prepare a three-minute story. |
| End | **Results and retro** | Leaderboard. Per team: the change that mattered most, and one thing that did not work. Then the awards. |

### Notes

**Traces.** Every run writes `trace.jsonl` and `summary.json` under `runs/`. With Phoenix running,
which is automatic in a Codespace, every run is also a trace there.
[Reading a trace](../agents/README.md#reading-a-trace-in-phoenix) shows how to open one.

**Context.** A skill or a tool that doesn't change the score, the cost or the turns is still in
the prompt, and you pay for it on every run.

**One set of definitions.** The data shows what happened; how the city *counts* it is in the
[interviews](interviews.md). Write those rules down once, in a place every station reads.

**Practice runs.** `factory line` on a practice request is the final in small, with the same line
and the same scoring but public answers. A run takes about two minutes and a few cents. Trust this
number over the station benchmarks, which grade one agent on clean inputs. `factory score` shows
correctness, efficiency and governance (90 points); the benchmark points are added in the final.

## The final

- The request is a GitHub issue in the organisers' repository: numbered questions, and an *Answers*
  section with the JSON format to answer in.
- Your factory runs in the organisers' pipeline (`.github/workflows/competition.yml`), at the commit of
  your pull request at the freeze. From your fork it takes `agents/` and `benchmark/cases/`.
  Everything else is the organisers' code: the base agent, the line, the data, the graders, the
  dependencies.
- The line is `factory line`: the stations in your `agents/line.yaml`, with as many rework rounds as
  it allows. If intake does not return a `ready` spec, the line stops and there are no answers.
- One run, 45 minutes, on an API key with a spend limit. No reruns for bad luck.
- The score is posted on your pull request.

## Rules

- **Your factory, the organisers' pipeline.** You may change anything under `agents/` and add cases
  under `benchmark/cases/`. Python packages are fixed in `pyproject.toml`, which has dbt, duckdb and
  checkup. If you need another one, ask at the kick-off and everyone gets it.
- **Improve at least one agent**, with a measured gain on its benchmark. A line of untouched
  baselines doesn't qualify for the podium.
- **No right answers in the agents' context.** That means no copies of
  `benchmark/products/*/answers.json`, and no numbers from them in instructions, skills or tools.
  Knowledge about the city's data is fine; a good skill is made of it.
- **No human in the loop.** The agents may not fetch anything somebody wrote after the request was
  opened. Facilitators read the diff of the winning teams.
- **Measure before you claim.** Agents are noisy, so one run proves nothing. Repeat, and look at the spread.
