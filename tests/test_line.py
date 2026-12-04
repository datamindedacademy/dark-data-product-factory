"""The line with fake agents: hand-offs, the shape check, rework and scoring, without a model."""

import asyncio
import json
import shutil

from factory import competition, paths

FAKE = '''
import json, pathlib
TASK = "fake"

class Out:
    messages, metrics, status = [], None, "completed"

class Fake:
    model, tool_hooks = type("M", (), {{"id": {model_id!r}}})(), []
    def __init__(self, ws): self.ws = pathlib.Path(ws)
    async def arun(self, task):
        {body}
        return Out()

def build(ws):
    return Fake(ws)
'''
INTAKE = 'self.ws.joinpath("output/spec.json").write_text(json.dumps({"status": "ready", "questions": []}))'
# first round: Q2 missing; after feedback: complete
IMPLEMENT = ('done = self.ws.joinpath("input/feedback.md").exists(); '
             'self.ws.joinpath("output/answers.json").write_text(json.dumps({"Q1": 1, **({"Q2": 2} if done else {})}))')
REVIEW = 'self.ws.joinpath("output/review.json").write_text(json.dumps({"verdict": "approve"}))'


def test_line_reworks_until_the_shape_is_right(tmp_path, monkeypatch):
    from factory import llm
    from factory.line import run_line

    for name, body in [("intake", INTAKE), ("implement", IMPLEMENT), ("review", REVIEW)]:
        (tmp_path / "agents" / name).mkdir(parents=True)
        (tmp_path / "agents" / name / "agent.py").write_text(
            FAKE.format(body=body, model_id=llm.MODEL)
        )
    shutil.copy(paths.AGENTS / "line.yaml", tmp_path / "agents" / "line.yaml")
    issue = tmp_path / "issue.md"
    issue.write_text('## Answers\n\n```json\n{"Q1": 0, "Q2": 0}\n```\n')
    monkeypatch.setattr(paths, "RUNS", tmp_path / "runs")

    out = asyncio.run(run_line(issue, agents_dir=tmp_path / "agents"))
    assert out["outcome"] == "answered" and out["answers"] == {"Q1": 1, "Q2": 2}
    assert [s["stage"] for s in out["stations"]] == ["intake", "implement", "review", "implement", "review"]

    sub = competition.export_submission(tmp_path / "sub")
    right = tmp_path / "right.json"
    right.write_text(json.dumps({"Q1": 1, "Q2": 3}))
    s = competition.score(sub, right, duration_s=60, cost_usd=0.0)
    assert s["points"]["correctness"] == 35.0 and s["points"]["efficiency"] == 7.5
    assert s["points"]["governance"] == 0 and sum(competition.POINTS.values()) == 100

    # own benchmark: a valid case counts unless the baseline already passes it
    cases = {"a.yaml": [True, ""], "b.yaml": [True, ""], "c.yaml": [False, ""]}
    assert competition.score(sub, right, cases=cases)["points"]["benchmark"] == 6.7  # no baseline run: 2 of 3
    assert competition.score(sub, right, cases=cases, baseline={"a.yaml": 1.0, "b.yaml": 0.4})["points"]["benchmark"] == 3.3


def test_governance_counts_the_models_the_answers_come_from(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "RUNS", tmp_path / "runs")
    project = tmp_path / "dbt"
    (project / "models").mkdir(parents=True)
    (project / "dbt_project.yml").write_text("name: city\nprofile: city\nmodel-paths: [models]\n")
    (project / "profiles.yml").write_text(
        "city:\n  target: dev\n  outputs:\n    dev: {type: duckdb, path: output/dbt/city.duckdb}\n")
    (project / "models" / "days.sql").write_text("select datum, neerslag_mm from read_csv('data/weer.csv')")
    (project / "models" / "loose.sql").write_text("select 1 as x")  # described nowhere, but not behind the answers
    (project / "models" / "answers.sql").write_text(
        "select 'Q1' as question, cast(null as varchar) as key, count(*)::double as value from {{ ref('days') }}\n"
        "union all select 'Q2', 'dry', count(*) from {{ ref('days') }} where neerslag_mm = 0\n"
        "union all select 'Q2', 'wet', count(*) from {{ ref('days') }} where neerslag_mm > 0")
    (project / "models" / "schema.yml").write_text(
        "models:\n  - name: days\n    description: one row per day\n    columns:\n"
        "      - name: datum\n        data_tests: [not_null]\n      - name: neerslag_mm\n  - name: answers\n")

    assert competition.rebuild(project, tmp_path / "rebuilt").startswith("built")
    from_dbt = json.loads((tmp_path / "rebuilt" / "dbt_answers.json").read_text())
    assert set(from_dbt) == {"Q1", "Q2"} and set(from_dbt["Q2"]) == {"dry", "wet"}
    # 2 models behind the answers, 1 described; 2 declared columns, 1 tested; the answers are the model's
    assert competition.governance(tmp_path / "rebuilt", from_dbt)[0] == 0.5
    # answers that did not come from the model: Q1 is another number, so half of them are reproduced
    assert competition.governance(tmp_path / "rebuilt", {**from_dbt, "Q1": 1})[0] == 0.25
    assert competition.governance(None, from_dbt)[0] == 0 and competition.governance(tmp_path / "rebuilt", None)[0] == 0


def test_case_change_needs_more_than_the_noise():
    from benchmark.harness import case_change

    c = lambda mean, stdev, n: {"mean": mean, "stdev": stdev, "runs": ["r"] * n}  # noqa: E731
    assert case_change(c(0.2, 0.05, 3), c(0.9, 0.05, 3)) == "better"
    assert case_change(c(0.9, 0.05, 3), c(0.2, 0.05, 3)) == "worse"
    assert case_change(c(0.5, 0.3, 3), c(0.7, 0.3, 3)) == "better?"
    assert case_change(c(0.0, 0.0, 1), c(1.0, 0.0, 1)) == "better?"
    assert case_change(c(0.5, 0.1, 3), c(0.5, 0.2, 3)) == ""
    assert case_change(None, c(1.0, 0.0, 3)) == ""

