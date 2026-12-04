"""specs/calendars.md — working days, crew days, resolution time, rain buckets."""

from __future__ import annotations

import datetime as dt

from factory.calendars import (
    is_crew_working_day,
    is_working_day,
    resolution_working_days,
    weather_bucket,
)


def test_resolution_july_2025_example() -> None:
    reported = dt.date(2025, 7, 9)
    solved = dt.date(2025, 7, 15)
    assert resolution_working_days(reported, solved) == 3


def test_crew_day_excludes_11_july() -> None:
    d = dt.date(2025, 7, 11)
    assert is_working_day(d)
    assert not is_crew_working_day(d)


def test_weather_buckets() -> None:
    assert weather_bucket(0) == "dry"
    assert weather_bucket(1) == "rainy"
    assert weather_bucket(0.5) == "in_between"