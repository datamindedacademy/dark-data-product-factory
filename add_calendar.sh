#!/usr/bin/env bash
# Adds the shared Leuven calendar skill + tools, wires them into intake and implement, and adds 2 calendar cases.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
git apply --whitespace=nowarn <<'PATCH'
diff --git a/agents/implement/agent.py b/agents/implement/agent.py
index ca60ca9..5c7524a 100644
--- a/agents/implement/agent.py
+++ b/agents/implement/agent.py
@@ -1,10 +1,13 @@
 """Implement: answers the questions of the spec from the data."""
 
+import sys
 from pathlib import Path
 
 from factory.agent import base_agent
 
 HERE = Path(__file__).parent
+sys.path.insert(0, str(HERE.parent / "shared"))  # agents/shared: code every station shares
+from leuven_calendar import calendar_tools  # noqa: E402
 
 # The message the agent gets. Yours to change, as long as the agent ends up writing output/answers.json.
 TASK = """Answer the questions in input/spec.json from the data in data/.
@@ -40,8 +43,8 @@ def build(workspace):
         # Who the agent is and how it works: which tables to trust, how to join them, what to check
         # before answering (is every day counted once? do the totals add up?).
         instructions=(HERE / "instructions.md").read_text(),
-        # skills=[HERE / "skills" / "leuven-data"],    # a folder with a SKILL.md (name + description on top)
-        # tools=[check_answers_tool(workspace), docs],     # functions, Agno toolkits or MCP servers
+        skills=[HERE.parent / "skills" / "leuven-calendar"],  # shared: how Leuven counts days
+        tools=calendar_tools(workspace),                 # check_date, resolution_days, write_calendar
         # effort="low",                                  # let the model reason first: low, medium or high
         # max_tool_calls=40,                             # the run stops after this many tool calls
     )
diff --git a/agents/intake/agent.py b/agents/intake/agent.py
index eccd9ab..7647dc4 100644
--- a/agents/intake/agent.py
+++ b/agents/intake/agent.py
@@ -1,11 +1,14 @@
 """Intake: turns the request into a spec that says how to answer each question."""
 
+import sys
 from pathlib import Path
 
 from factory.agent import base_agent
 from factory.contracts import json_schema
 
 HERE = Path(__file__).parent
+sys.path.insert(0, str(HERE.parent / "shared"))  # agents/shared: code every station shares
+from leuven_calendar import calendar_tools  # noqa: E402
 
 # The message the agent gets. Yours to change, as long as the agent ends up writing output/spec.json.
 TASK = f"""Read the request in input/issue.md. Write output/spec.json in this format:
@@ -34,8 +37,8 @@ def build(workspace):
         # Who the agent is and how it works. The city's rules from the interviews could go here,
         # or in a skill so implement and review can share them.
         instructions=(HERE / "instructions.md").read_text(),
-        # skills=[HERE / "skills" / "leuven-rules"],   # a folder with a SKILL.md (name + description on top)
-        # tools=[list_tables_tool(workspace)],           # functions or Agno toolkits
+        skills=[HERE.parent / "skills" / "leuven-calendar"],  # shared: how Leuven counts days
+        tools=calendar_tools(workspace),                 # check_date, resolution_days, write_calendar
         # effort="low",                                  # let the model reason first: low, medium or high
         # max_tool_calls=40,                             # the run stops after this many tool calls
     )
diff --git a/agents/shared/leuven_calendar.py b/agents/shared/leuven_calendar.py
new file mode 100644
index 0000000..d3aa314
--- /dev/null
+++ b/agents/shared/leuven_calendar.py
@@ -0,0 +1,113 @@
+"""Leuven's calendar rules in code, so the model never reasons about dates (specs/calendars.md).
+
+Plain functions, plus calendar_tools(workspace): the three tools the agents get.
+"""
+
+from __future__ import annotations
+
+import csv
+from datetime import date, timedelta
+from pathlib import Path
+
+FLEMISH_HOLIDAY = (7, 11)  # 11 July: not a public holiday, but the city's crews are off
+
+
+def easter(year: int) -> date:
+    """Easter Sunday (Gregorian calendar, the 'anonymous' algorithm)."""
+    a, b, c = year % 19, year // 100, year % 100
+    d, e = b // 4, b % 4
+    f = (b + 8) // 25
+    g = (b - f + 1) // 3
+    h = (19 * a + b - d - g + 15) % 30
+    i, k = c // 4, c % 4
+    l = (32 + 2 * e + 2 * i - h - k) % 7
+    m = (a + 11 * h + 22 * l) // 451
+    month = (h + l - 7 * m + 114) // 31
+    day = (h + l - 7 * m + 114) % 31 + 1
+    return date(year, month, day)
+
+
+def public_holidays(year: int) -> dict[date, str]:
+    """Belgium's ten public holidays of a year."""
+    e = easter(year)
+    return {
+        date(year, 1, 1): "New Year's Day",
+        e + timedelta(days=1): "Easter Monday",
+        date(year, 5, 1): "Labour Day",
+        e + timedelta(days=39): "Ascension",
+        e + timedelta(days=50): "Whit Monday",
+        date(year, 7, 21): "National Day",
+        date(year, 8, 15): "Assumption",
+        date(year, 11, 1): "All Saints' Day",
+        date(year, 11, 11): "Armistice Day",
+        date(year, 12, 25): "Christmas Day",
+    }
+
+
+def is_working_day(d: date) -> bool:
+    """Monday to Friday, not a public holiday."""
+    return d.weekday() < 5 and d not in public_holidays(d.year)
+
+
+def is_crew_working_day(d: date) -> bool:
+    """A working day that is not 11 July: the city's crews are off on the Flemish holiday."""
+    return is_working_day(d) and (d.month, d.day) != FLEMISH_HOLIDAY
+
+
+def crew_working_days_between(reported: date, solved: date) -> int:
+    """Resolution time: crew working days after the report day, up to and including the solve day."""
+    n, d = 0, reported + timedelta(days=1)
+    while d <= solved:
+        n += is_crew_working_day(d)
+        d += timedelta(days=1)
+    return n
+
+
+def _day(text: str) -> date:
+    return date.fromisoformat(str(text).strip()[:10])
+
+
+def calendar_tools(workspace: Path) -> list:
+    """The calendar tools for one workspace."""
+
+    def check_date(day: str) -> str:
+        """Is a date (YYYY-MM-DD) a working day and a crew working day in Leuven? Says why not."""
+        d = _day(day)
+        why = []
+        if d.weekday() >= 5:
+            why.append("weekend")
+        if d in public_holidays(d.year):
+            why.append(f"public holiday ({public_holidays(d.year)[d]})")
+        if (d.month, d.day) == FLEMISH_HOLIDAY:
+            why.append("11 July, Flemish holiday: crews are off")
+        return (f"{d.isoformat()} ({d:%A}): working day {'yes' if is_working_day(d) else 'no'}, "
+                f"crew working day {'yes' if is_crew_working_day(d) else 'no'}"
+                + (f". Reason: {'; '.join(why)}" if why else ""))
+
+    def resolution_days(reported: str, solved: str) -> str:
+        """How many crew working days a report took to solve (YYYY-MM-DD dates). The report day
+        doesn't count, the solve day does; weekends, public holidays and 11 July are skipped."""
+        r, s = _day(reported), _day(solved)
+        if s < r:
+            return "error: solved is before reported"
+        counted = [d for d in (r + timedelta(days=i) for i in range(1, (s - r).days + 1)) if is_crew_working_day(d)]
+        return f"{len(counted)} crew working days (counted: {', '.join(f'{d:%a} {d}' for d in counted) or 'none'})"
+
+    def write_calendar(first_year: int = 2024, last_year: int = 2025) -> str:
+        """Write output/calendar.csv: one row per day with weekday, public_holiday, working_day and
+        crew_working_day. Join it in your analysis instead of working out dates yourself."""
+        path = workspace / "output" / "calendar.csv"
+        path.parent.mkdir(parents=True, exist_ok=True)
+        with path.open("w", newline="") as f:
+            w = csv.writer(f)
+            w.writerow(["date", "weekday", "public_holiday", "working_day", "crew_working_day"])
+            d = date(first_year, 1, 1)
+            while d.year <= last_year:
+                w.writerow([d.isoformat(), f"{d:%A}", public_holidays(d.year).get(d, ""),
+                            is_working_day(d), is_crew_working_day(d)])
+                d += timedelta(days=1)
+        return (f"Wrote {path.relative_to(workspace)} ({first_year}-{last_year}). In DuckDB: "
+                "read_csv_auto('output/calendar.csv'). Normal working day: where working_day. "
+                "Resolution time: count(*) of crew_working_day rows with date > reported and date <= solved.")
+
+    return [check_date, resolution_days, write_calendar]
diff --git a/agents/shared/test_leuven_calendar.py b/agents/shared/test_leuven_calendar.py
new file mode 100644
index 0000000..4ff1c0a
--- /dev/null
+++ b/agents/shared/test_leuven_calendar.py
@@ -0,0 +1,53 @@
+"""Tests for the calendar rules (specs/calendars.md). Run: pytest agents/shared"""
+
+from datetime import date
+
+from leuven_calendar import (calendar_tools, crew_working_days_between, is_crew_working_day,
+                             is_working_day, public_holidays)
+
+
+def test_public_holidays_2025_match_the_spec():
+    assert sorted(public_holidays(2025)) == [date(2025, 1, 1), date(2025, 4, 21), date(2025, 5, 1),
+                                            date(2025, 5, 29), date(2025, 6, 9), date(2025, 7, 21),
+                                            date(2025, 8, 15), date(2025, 11, 1), date(2025, 11, 11),
+                                            date(2025, 12, 25)]
+
+
+def test_moving_holidays_2024():
+    assert date(2024, 4, 1) in public_holidays(2024)   # Easter Monday
+    assert date(2024, 5, 9) in public_holidays(2024)   # Ascension
+    assert date(2024, 5, 20) in public_holidays(2024)  # Whit Monday
+
+
+def test_working_day():
+    assert is_working_day(date(2025, 4, 22))       # Tuesday
+    assert not is_working_day(date(2025, 4, 21))   # Easter Monday
+    assert not is_working_day(date(2025, 4, 19))   # Saturday
+
+
+def test_11_july_is_off_for_crews_only():
+    assert is_working_day(date(2025, 7, 11))
+    assert not is_crew_working_day(date(2025, 7, 11))
+
+
+def test_spec_example_9_to_15_july_is_3_days():
+    assert crew_working_days_between(date(2025, 7, 9), date(2025, 7, 15)) == 3
+
+
+def test_same_day_is_0_and_next_day_is_1():
+    assert crew_working_days_between(date(2025, 3, 4), date(2025, 3, 4)) == 0
+    assert crew_working_days_between(date(2025, 3, 4), date(2025, 3, 5)) == 1
+
+
+def test_working_days_in_2025():
+    days = [date(2025, 1, 1) + __import__("datetime").timedelta(n) for n in range(365)]
+    assert sum(map(is_working_day, days)) == 252  # 261 weekdays, 9 holidays on a weekday (1 Nov is a Saturday)
+
+
+def test_tools(tmp_path):
+    check_date, resolution_days, write_calendar = calendar_tools(tmp_path)
+    assert "crew working day no" in check_date("2025-07-11")
+    assert resolution_days("2025-07-09", "2025-07-15").startswith("3 ")
+    write_calendar(2025, 2025)
+    lines = (tmp_path / "output" / "calendar.csv").read_text().splitlines()
+    assert len(lines) == 366 and lines[0].startswith("date,weekday")
diff --git a/agents/skills/leuven-calendar/SKILL.md b/agents/skills/leuven-calendar/SKILL.md
new file mode 100644
index 0000000..321df52
--- /dev/null
+++ b/agents/skills/leuven-calendar/SKILL.md
@@ -0,0 +1,47 @@
+---
+name: leuven-calendar
+description: How the City of Leuven counts days. Use for any question about working days ("gewone werkdag", "werkdagen"), public holidays, 11 July, how long something took to solve (resolution time in days), or rainy and dry days.
+---
+
+# Leuven's calendar
+
+Dates are rules, not reasoning: use the tools, never work out a weekday or a holiday yourself.
+
+## Definitions
+
+- **Working day**: Monday to Friday, not a Belgian public holiday.
+- **Crew working day**: a working day that is not **11 July** (Flemish holiday: not a public holiday, but the city's crews are off).
+- **Public holidays 2025**: 1 January, 21 April (Easter Monday), 1 May, 29 May (Ascension), 9 June (Whit Monday), 21 July, 15 August, 1 November, 11 November, 25 December. Other years: the tools know them.
+- **Rainy day**: at least **1 mm** of rain. **Dry day**: exactly **0 mm**. A day in between is neither: leave it out of both.
+
+## Which one to use
+
+| Question | Use |
+|---|---|
+| a "normal working day" (gewone werkdag), e.g. traffic or cycling averages | **working days** |
+| how fast something was solved (opgelost, doorlooptijd, resolution time) | **crew working days**: the report day does not count, the solve day does |
+| rain versus dry | the 1 mm / 0 mm rule, nothing else |
+
+Example: reported Wednesday 9 July 2025, solved Tuesday 15 July → **3** crew working days (Thu 10 = 1, Fri 11 July skipped, Mon 14 = 2, Tue 15 = 3).
+
+## The tools
+
+- `check_date("2025-07-11")`: is one date a working day and a crew working day, and why not.
+- `resolution_days("2025-07-09", "2025-07-15")`: crew working days for one report.
+- `write_calendar(2024, 2025)`: writes `output/calendar.csv` (date, weekday, public_holiday, working_day, crew_working_day). Join it in your analysis for many rows:
+
+```sql
+-- normal working days only
+select ... from t join read_csv_auto('output/calendar.csv') c on c.date = t.day where c.working_day
+
+-- resolution time per report, in crew working days
+select m.melding_id,
+       (select count(*) from read_csv_auto('output/calendar.csv') c
+        where c.crew_working_day and c.date > m.gemeld_op and c.date <= m.opgelost_op) as days
+from meldingen m
+```
+
+## Watch out
+
+- Hourly data is in **UTC**: convert to local time (Europe/Brussels) **before** taking the date, otherwise late-evening hours land on the wrong day.
+- 11 July only matters for crew metrics (resolution time), not for a normal working day.
diff --git a/benchmark/cases/line/line-06-lamp-11-juli.yaml b/benchmark/cases/line/line-06-lamp-11-juli.yaml
new file mode 100644
index 0000000..5bdfc2d
--- /dev/null
+++ b/benchmark/cases/line/line-06-lamp-11-juli.yaml
@@ -0,0 +1,8 @@
+id: line-06-lamp-11-juli
+stage: line
+question: Een buurtbewoner meldde op 9 juli 2025 een defecte straatlamp (melding M06777). Hoeveel werkdagen duurde het voor die melding opgelost was?
+answer: 2 working days. Reported Wednesday 9 July, solved Monday 14 July. The report day does not count; Thursday 10 = 1; Friday 11 July is the Flemish holiday, when the crews are off; Monday 14 = 2. Ignoring 11 July gives 3, counting calendar days gives 5.
+tags: [kalender, meldingen]
+grading:
+  type: number
+  value: 2
diff --git a/benchmark/cases/line/line-07-lamp-hemelvaart.yaml b/benchmark/cases/line/line-07-lamp-hemelvaart.yaml
new file mode 100644
index 0000000..bd52742
--- /dev/null
+++ b/benchmark/cases/line/line-07-lamp-hemelvaart.yaml
@@ -0,0 +1,8 @@
+id: line-07-lamp-hemelvaart
+stage: line
+question: Hoeveel werkdagen had de stad nodig om melding M06236 op te lossen, de kapotte verlichting die op 28 mei 2025 via de app gemeld werd?
+answer: 2 working days. Reported Wednesday 28 May, solved Monday 2 June. The report day does not count; Thursday 29 May is Ascension, a public holiday; Friday 30 = 1; Monday 2 June = 2. Counting all weekdays gives 3, calendar days 5.
+tags: [kalender, meldingen]
+grading:
+  type: number
+  value: 2
PATCH
echo "Calendar skill, tools and cases added. Now run: pytest -q agents/shared"
