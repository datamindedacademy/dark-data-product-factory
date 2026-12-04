# Reference SQL beside the implement agent

The fietsers product repeats Telraam counting rules (UTC, uptime, full-day exclusion, gewone
werkdag, rain split) on every LLM run. We keep `agents/shared/leuven/fietsers_reference.py` and
`agents/implement/sql/fietsers.sql` as tested references; implement instructions tell the model to
adapt them instead of re-deriving rules. Trade-off: less flexibility on novel questions vs fewer wrong
numbers and cheaper runs. Intake still inlines rules into each spec question for review and grading.