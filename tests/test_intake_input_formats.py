"""Intake tools accept practice issue.md, line harness requests, and plain question text."""

from __future__ import annotations

import importlib.util
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import pytest

from benchmark.core import Case
from benchmark.stages.line import request as line_request
from factory import paths


def _load_intake_agent():
    spec = importlib.util.spec_from_file_location(
        "intake_agent", paths.AGENTS / "intake" / "agent.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    return mod


def _workspace(tmp_path: Path) -> Path:
    ws = tmp_path / "ws"
    (ws / "input").mkdir(parents=True)
    (ws / "output").mkdir()
    return ws


@dataclass(frozen=True)
class IntakeFormatRow:
    family: str
    issue_format: str
    tool_attr: str
    line_yaml: str | None
    product_issue: Path | None

    def issue_text(self) -> str:
        if self.issue_format == "product":
            assert self.product_issue is not None
            return self.product_issue.read_text()
        assert self.line_yaml is not None
        case = Case.load(paths.CASES / "line" / self.line_yaml)
        if self.issue_format == "line":
            return line_request(case)
        return case.input["question"]


_ROWS: list[IntakeFormatRow] = []
for _family, _product, _line_yaml, _tool in (
    ("fietsers", paths.PRODUCTS / "fietsers" / "issue.md", "line-01-gemeentestraat.yaml", "write_fietsers_spec_tool"),
    ("parkeren", paths.PRODUCTS / "parkeren" / "issue.md", "line-04-bruul-vol.yaml", "write_parkeren_spec_tool"),
    ("buurten", paths.PRODUCTS / "buurten" / "issue.md", "line-02-twee-buurten.yaml", "write_buurten_spec_tool"),
    ("meldingen", paths.PRODUCTS / "meldingen" / "issue.md", "line-06-zwerfvuil-2025.yaml", "write_meldingen_spec_tool"),
):
    for _fmt in ("product", "line", "plain"):
        _ROWS.append(
            IntakeFormatRow(_family, _fmt, _tool, _line_yaml, _product)
        )

for _family, _product, _tool in (
    ("parking_kosten", paths.PRODUCTS / "parking_kosten" / "issue.md", "write_parking_kosten_spec_tool"),
    ("nachtlawaai", paths.PRODUCTS / "nachtlawaai" / "issue.md", "write_nachtlawaai_spec_tool"),
):
    _ROWS.append(
        IntakeFormatRow(_family, "product", _tool, None, _product)
    )


@pytest.mark.parametrize(
    "row",
    _ROWS,
    ids=[f"{r.family}-{r.issue_format}" for r in _ROWS],
)
def test_intake_tools_accept_input_format(row: IntakeFormatRow, tmp_path: Path) -> None:
    mod = _load_intake_agent()
    ws = _workspace(tmp_path)
    (ws / "input" / "issue.md").write_text(row.issue_text())
    mod._seed_workspace(ws)
    tool: Callable[[], str] = getattr(mod, row.tool_attr)(ws)
    out = tool()
    assert out.startswith("{"), out
    assert (ws / "output" / "spec.json").is_file()
    assert mod.check_spec_keywords_tool(ws)().startswith("OK")


def test_check_spec_keywords_unknown_plain_issue(tmp_path: Path) -> None:
    mod = _load_intake_agent()
    ws = _workspace(tmp_path)
    (ws / "input" / "issue.md").write_text("Hoeveel bomen staan er in Leuven?")
    mod._seed_workspace(ws)
    assert mod.check_spec_keywords_tool(ws)() == "error: issue is not a known practice product."


def test_wrong_write_tool_returns_error(tmp_path: Path) -> None:
    mod = _load_intake_agent()
    ws = _workspace(tmp_path)
    (ws / "input" / "issue.md").write_text(
        (paths.PRODUCTS / "fietsers" / "issue.md").read_text()
    )
    mod._seed_workspace(ws)
    assert mod.write_parkeren_spec_tool(ws)().startswith("error:")


def test_prime_plain_fietsers_question_writes_gradable_spec(
    monkeypatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("LLM_API_KEY", "test")
    monkeypatch.delenv("FACTORY_NO_PRIME", raising=False)
    mod = _load_intake_agent()
    ws = _workspace(tmp_path)
    case = Case.load(paths.CASES / "line" / "line-01-gemeentestraat.yaml")
    (ws / "input" / "issue.md").write_text(case.input["question"])
    mod.build(ws)
    assert (ws / "output" / "spec.json").is_file()
    assert mod.check_spec_keywords_tool(ws)().startswith("OK")