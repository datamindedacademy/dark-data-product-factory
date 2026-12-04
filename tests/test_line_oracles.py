"""Line benchmark numbers match reference helpers."""

from __future__ import annotations

from benchmark.core import Case
from factory import paths
from factory.buurten_reference import residents_on
from factory.fietsers_reference import mean_weekday_bikes
from factory.meldingen_reference import compute_meldingen_answers
from factory.parkeren_reference import compute_parkeren_answers

DATA = paths.DATA


def _line_cases() -> list[Case]:
    out = []
    for p in sorted((paths.CASES / "line").glob("*.yaml")):
        out.append(Case.load(p))
    return out


def test_line_grading_values_match_references() -> None:
    parkeren = compute_parkeren_answers(DATA)
    meldingen = compute_meldingen_answers(DATA)

    for case in _line_cases():
        g = case.expected["grading"]
        if g.get("type") != "number":
            continue
        cid = case.id
        if cid == "line-01-gemeentestraat":
            ref = mean_weekday_bikes(DATA, "Gemeentestraat")
            assert abs(g["value"] - ref) / ref < 0.005
        elif cid == "line-03-diestsesteenweg":
            assert abs(g["value"] - mean_weekday_bikes(DATA, "Diestsesteenweg")) < 1e-6
        elif cid == "line-04-bruul-vol":
            assert g["value"] == parkeren["Q2"]["Bruul"]
        elif cid == "line-05-brusselsestraat-droog":
            assert abs(g["value"] - mean_weekday_bikes(DATA, "Brusselsestraat", weather="dry")) < 1e-6
        elif cid == "line-06-zwerfvuil-2025":
            assert g["value"] == meldingen["Q1"]["meldingen"]
        elif cid == "line-07-verlichting-crew-dagen":
            assert abs(g["value"] - meldingen["Q3"]["dagen"]) < 1e-9
        elif cid == "line-02-twee-buurten":
            vals = g["values"]
            assert vals["Redingen"] == residents_on(DATA, "REDINGEN")
            assert vals["Sint-Maartensdal"] == residents_on(DATA, "SINT-MAARTENSDAL")