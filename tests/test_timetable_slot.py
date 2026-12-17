import pytest

from src.models.timetable_slot import TimetableSlot


def test_create_timetable_slot():
    slot = TimetableSlot("Monday", "09:00", "Study Python", "10:00")

    assert slot.day == "Monday"
    assert slot.time == "09:00"
    assert slot.task_name == "Study Python"
    assert slot.end_time == "10:00"


def test_invalid_day():
    with pytest.raises(ValueError):
        TimetableSlot("InvalidDay", "09:00", "Study")


def test_empty_event_title():
    with pytest.raises(ValueError):
        TimetableSlot("Monday", "09:00", "")


def test_invalid_time_format():
    with pytest.raises(ValueError):
        TimetableSlot("Monday", "25:00", "Study")


def test_end_time_before_start_time():
    with pytest.raises(ValueError):
        TimetableSlot("Monday", "12:00", "Study", "10:00")


def test_equal_start_and_end_time():
    with pytest.raises(ValueError):
        TimetableSlot("Monday", "10:00", "Study", "10:00")


def test_timetable_to_dict():
    slot = TimetableSlot("Tuesday", "14:00", "Exercise", "15:00")

    result = slot.to_dict()

    assert result["day"] == "Tuesday"
    assert result["time"] == "14:00"
    assert result["task_name"] == "Exercise"
    assert result["end_time"] == "15:00"


def test_timetable_from_dict():
    data = {
        "day": "Wednesday",
        "time": "11:00",
        "task_name": "Reading",
        "end_time": "12:00",
        "series_id": None,
    }

    slot = TimetableSlot.from_dict(data)

    assert slot.day == "Wednesday"
    assert slot.time == "11:00"
    assert slot.task_name == "Reading"
    assert slot.end_time == "12:00"
