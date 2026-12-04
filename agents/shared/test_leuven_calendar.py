"""Tests for the calendar rules (specs/calendars.md). Run: pytest agents/shared"""

from datetime import date

from leuven_calendar import (calendar_tools, crew_working_days_between, is_crew_working_day,
                             is_working_day, public_holidays)


def test_public_holidays_2025_match_the_spec():
    assert sorted(public_holidays(2025)) == [date(2025, 1, 1), date(2025, 4, 21), date(2025, 5, 1),
                                            date(2025, 5, 29), date(2025, 6, 9), date(2025, 7, 21),
                                            date(2025, 8, 15), date(2025, 11, 1), date(2025, 11, 11),
                                            date(2025, 12, 25)]


def test_moving_holidays_2024():
    assert date(2024, 4, 1) in public_holidays(2024)   # Easter Monday
    assert date(2024, 5, 9) in public_holidays(2024)   # Ascension
    assert date(2024, 5, 20) in public_holidays(2024)  # Whit Monday


def test_working_day():
    assert is_working_day(date(2025, 4, 22))       # Tuesday
    assert not is_working_day(date(2025, 4, 21))   # Easter Monday
    assert not is_working_day(date(2025, 4, 19))   # Saturday


def test_11_july_is_off_for_crews_only():
    assert is_working_day(date(2025, 7, 11))
    assert not is_crew_working_day(date(2025, 7, 11))


def test_spec_example_9_to_15_july_is_3_days():
    assert crew_working_days_between(date(2025, 7, 9), date(2025, 7, 15)) == 3


def test_same_day_is_0_and_next_day_is_1():
    assert crew_working_days_between(date(2025, 3, 4), date(2025, 3, 4)) == 0
    assert crew_working_days_between(date(2025, 3, 4), date(2025, 3, 5)) == 1


def test_working_days_in_2025():
    days = [date(2025, 1, 1) + __import__("datetime").timedelta(n) for n in range(365)]
    assert sum(map(is_working_day, days)) == 252  # 261 weekdays, 9 holidays on a weekday (1 Nov is a Saturday)


def test_tools(tmp_path):
    check_date, resolution_days, write_calendar = calendar_tools(tmp_path)
    assert "crew working day no" in check_date("2025-07-11")
    assert resolution_days("2025-07-09", "2025-07-15").startswith("3 ")
    write_calendar(2025, 2025)
    lines = (tmp_path / "output" / "calendar.csv").read_text().splitlines()
    assert len(lines) == 366 and lines[0].startswith("date,weekday")
