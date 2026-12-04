"""specs/student-rooms.md examples on 1 January 2024."""

from __future__ import annotations

from factory.student_rooms import is_room_eligible


def test_room_eligibility_examples_2024() -> None:
    y = 2024
    assert is_room_eligible(2019, None, y)
    assert is_room_eligible(2019, 2024, y)
    assert not is_room_eligible(2019, 2023, y)
    assert not is_room_eligible(2024, None, y)