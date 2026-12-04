# Intake

Turns the request into a spec: for each question, how to compute the answer. Says so when the data
can't answer it.

![Intake reads input/issue.md and writes output/spec.json: ready with a definition per question, or infeasible with a reason](io.svg)

The intake knows nothing about Leuven. Everything the city's people say in the videos, it has to
get from you. If the spec doesn't name a rule, implement won't apply it.

**Steps to try, cheapest first**
1. **Instructions.** Tell it what a good spec has: which table, which filter, which window, which
   rule, and what to do when a word in the question is vague ("a working day", "full", "residents").
2. **A skill with the city's rules.** Watch the videos, write down every rule in your own words,
   and put them in `agents/rules.md`. One rule per paragraph, with the words a request
   uses for it. Intake and review both read that file.
3. **A tool.** `list_tables` in `agent.py` shows the data in one call. A tool that returns the
   columns and a few rows of one table saves turns too.
4. **Reasoning** (`effort="low"`). Helps when a question has several traps at once. Costs tokens.

**Challenge.** Intake reads the data on every run to find out which tables and columns exist, and
writes each rule out again in the spec. Get it to a spec in two or three turns: it names
definitions that already exist (a dbt model, a tested function) instead of describing them. A spec
that names a definition is one implement cannot misread. Measure the turns and dollars per run in
`factory bench report`, at the same score.

**Cases to add** (`benchmark/cases/intake/`, copy `intake-03-buurten.yaml`)
- **Same rule, new request.** For each rule in the videos, write a short request that needs it,
  about another street, neighbourhood or year. Expect `ready` and the words the spec must mention.
- **The data can't answer.** Ask for something no table has (like `intake-04` and `intake-05`).
  Expect `infeasible` or `needs_clarification`. Without these, an agent that always says `ready` wins.
- **Vague on purpose.** A question that two people would answer differently ("how busy is it?").
  Expect `needs_clarification`.
- **Several traps in one question.** The final's questions combine rules.
