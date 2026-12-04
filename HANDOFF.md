# Handoff: branch `Maria`

Written on 4 December 2026, when the work was paused and the Codespace closed.

**Status: a proposal.** I would like this version to be the one we move on with. Nothing here is
merged. I have not touched `main`, `Reza` or `dev`, and I will not merge or force-push anything
without the team's OK. The branch is based on `main` at `94a19e6`, and is open as a draft pull
request so you can read the diff and comment.

## Where it stands

| Station / run | Score | Cost per run | Notes |
|---|---|---|---|
| Intake benchmark (5 cases, 3 repeats) | 1.000 | about $0.005 | 4.2 turns, from $0.0096 / 7.2 turns after the first rules |
| Review benchmark (11 cases, 3 repeats) | 1.000 | about $0.012 | two clean controls, no false alarms |
| Implement benchmark (3 cases, 3 repeats) | 1.000 | about $0.019 | was 0.426 before the rules were added |
| Whole line (10 line cases, 1 run) | 1.000 | about $0.022 per case | was 0.85 before the last two rule fixes |
| `factory score` on the fietsers practice request | 70 / 70 correctness | $0.03, 1 min | efficiency 14 / 15 |

The benchmark results are not in git (`runs/` and `benchmark/results/` are ignored), so these are
the numbers from my runs. Everything can be rerun, see "How to check it" below.

Points left: **governance, 5 points**. There is no dbt project in `output/dbt`. That is the
only part of the final score still open, and the README's challenge says it would also cut the
cost per run.

## What is in this branch

1. **One rules file for all agents: `agents/rules.md`.** All the interview rules (whole
   municipality, working days and holidays, rainy and dry days, neighbourhoods, residents and
   student rooms, reports and wijkploeg, UTC, Telraam, parking). Intake, implement and review
   each add it to their own instructions. Edit a rule in one place.
2. **Intake** (`agents/intake/`): the `list_tables` tool, small lookups only (the analyst computes
   the answers), brief definitions, the spec in English, and no `read_file` on data files.
3. **Implement** (`agents/implement/`): the rules, a checklist, and the `check_answers` tool.
4. **Review** (`agents/review/`): reviews only the numbered questions, recomputes once, and reports
   only real defects (not rounding under 0.5%).
5. **20 new benchmark cases** under `benchmark/cases/`: 8 line cases (`line-03` to `line-10`),
   5 intake cases (`intake-06` to `intake-10`, the last-numbered `intake-07` is in
   `benchmark/cases/extra/`) and 7 review cases (`review-05` to `review-11`, with fixtures).

## Things we learned (please read before changing the rules)

- **A rule for one data source leaks to another.** The Telraam "complete day" rule was applied to
  questions with no hours, and to the parking feed. Both are now scoped in `agents/rules.md`.
- **11 July is a day off for the crews only**, for solve times. It is a normal working day for
  every other question.
- **"Op een gewone werkdag" asks for the mean per working day**, not the total.
- **Never open a data file with `read_file`.** `koten.csv` is 700,000 characters. One run cost
  $1.12 instead of $0.01 because of it.
- **Skills cost more than the rules in the prompt** for this size of rules ($0.0131 against
  $0.0096 per intake run), because the questions touch several topics. I tried five skills and went
  back to one shared file.
- **The intake benchmark only checks keywords**, so it cannot see wrong definitions. The line cases
  are what found the real mistakes. Run them after every rule change.

## The final's benchmark points

The final takes only the **first 6 new case files by path** (`benchmark/cases/<dir>/<file>.yaml`),
and a case counts when the baseline agents score under 0.99 on it. The first six in this branch are
`intake-06`, `08`, `09`, `10`, `line-03` and `line-04`, and the baseline fails all six. A new case
that sorts before `intake-06` (for example under `implement/`) would push one of them out.

## Where this overlaps with other branches (please decide together)

`origin/Reza` (two commits) changes the same files, so merging will conflict:

- `agents/intake/agent.py` and `agents/implement/agent.py`: Reza adds a `skills=` line and a
  `leuven_tools` import. This branch uses `agents/rules.md`, the `list_tables` tool and
  `check_answers`.
- Reza's `agents/skills/leuven-rules/SKILL.md` and `agents/leuven_tools.py` cover similar rules in a
  different form. Worth checking: `leuven_tools.py` keeps hours with `uptime > 0.5`, and Koen says
  to throw away only hours **below** 0.5, so 0.5 itself is kept (`>= 0.5` here).
- Reza's cases `line-03`, `04`, `05` have different file names from mine, so they do not collide,
  but they would use up places among the first six.

`origin/dev` has one commit (`438fc8f`), also in `agents/intake/`. I have not tried to merge it.

Suggestion: keep the shared rules file and the tools from this branch, and bring Reza's Telraam
tools in on top of it if the team wants them. I have not done this, because it is not mine to
decide.

## How to check it

```
factory bench run intake --repeats 3        # 5 cases
factory bench run review --repeats 3        # 11 cases
factory bench run implement --repeats 3     # 3 cases
factory bench run line                      # 10 line cases, the most expensive (about $0.4)
factory bench run intake --suite benchmark/cases/extra
factory line --issue benchmark/products/fietsers/issue.md && factory score
```

## What to do next

1. Team: read the draft pull request and say whether this version moves on.
2. Decide how to combine it with Reza's branch (see above).
3. Governance: a dbt project in `output/dbt` with an `answers` model, descriptions and tests (the
   contract is in `docs/capstone-day.md`, section "The dbt project your line delivers").
