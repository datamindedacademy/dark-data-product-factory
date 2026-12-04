"""Resident reports about litter, and resolution time in working days (request 206). In pandas."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

m = pd.read_csv("data/meldingen.csv", parse_dates=["gemeld_op", "opgelost_op"])

# Resident reports only: the wijkploeg is the city's own crew.
r = m[m["kanaal"] != "wijkploeg"].sort_values(["gemeld_op", "melding_id"])

# A duplicate follows the previous resident report of the same categorie and sector within 3 days.
# diff() runs over 2024 and 2025 together, so early January can follow late December.
gap = r.groupby(["categorie", "CD_SECTOR"])["gemeld_op"].diff()
r = r[~(gap <= pd.Timedelta(days=3))]

# Crew working days: Mon-Fri, no Belgian public holidays, no 11 July.
off = pd.to_datetime([
    "2024-01-01", "2024-04-01", "2024-05-01", "2024-05-09", "2024-05-20", "2024-07-11",
    "2024-07-21", "2024-08-15", "2024-11-01", "2024-11-11", "2024-12-25",
    "2025-01-01", "2025-04-21", "2025-05-01", "2025-05-29", "2025-06-09", "2025-07-11",
    "2025-07-21", "2025-08-15", "2025-11-01", "2025-11-11", "2025-12-25",
]).values.astype("datetime64[D]")
solved = r[(r["status"] == "opgelost") & r["opgelost_op"].notna()].copy()
# busday_count counts [begin, end): shift both ends a day to get (gemeld_op, opgelost_op].
start = solved["gemeld_op"].values.astype("datetime64[D]") + np.timedelta64(1, "D")
end = solved["opgelost_op"].values.astype("datetime64[D]") + np.timedelta64(1, "D")
solved["werkdagen"] = np.busday_count(start, end, holidays=off)
assert np.busday_count(np.datetime64("2025-07-10"), np.datetime64("2025-07-16"), holidays=off) == 3

y25 = solved[solved["gemeld_op"].dt.year == 2025]
july = y25[y25["gemeld_op"].dt.month == 7]
answers = {
    "Q1": {"meldingen": int(((r["categorie"] == "zwerfvuil") & (r["gemeld_op"].dt.year == 2025)).sum())},
    "Q2": {k: float(v) for k, v in y25.groupby("categorie")["werkdagen"].mean().items()},
    "Q3": {"werkdagen": float(july["werkdagen"].mean())},
}
Path("output").mkdir(exist_ok=True)
Path("output/answers.json").write_text(json.dumps(answers, indent=2))
