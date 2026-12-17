import pytest

from src.services.planner_service import PlannerService


@pytest.fixture
def planner():
    """Create a fresh planner for each test."""
    return PlannerService()


def test_add_task(planner):
    planner.add_task("Study Python", "High")

    assert len(planner.tasks) == 1
    assert planner.tasks[0].title == "Study Python"
    assert planner.tasks[0].priority == "High"


def test_delete_task(planner):
    planner.add_task("Exercise")

    planner.delete_task(1)

    assert len(planner.tasks) == 0


def test_edit_task(planner):
    planner.add_task("Study", "Low")

    planner.edit_task(1, "Study Python", "High")

    assert planner.tasks[0].title == "Study Python"
    assert planner.tasks[0].priority == "High"


def test_complete_task(planner):
    planner.add_task("Complete assignment")

    planner.complete_task(1)

    assert planner.tasks[0].completed is True


def test_progress_empty(planner):
    assert planner.get_progress() == 0


def test_progress_calculation(planner):
    planner.add_task("Task 1")
    planner.add_task("Task 2")

    planner.complete_task(1)

    assert planner.get_progress() == 50.0


def test_add_timetable_slot(planner):
    planner.add_timetable_slot("Monday", "09:00", "Study", "10:00")

    assert len(planner.timetable) == 1
    assert planner.timetable[0].task_name == "Study"


def test_delete_timetable_slot(planner):
    planner.add_timetable_slot("Monday", "09:00", "Study")

    planner.delete_timetable_slot(0)

    assert len(planner.timetable) == 0


def test_edit_timetable_slot(planner):
    planner.add_timetable_slot("Monday", "09:00", "Study")

    planner.edit_timetable_slot(0, "Tuesday", "10:00", "Exercise")

    slot = planner.timetable[0]

    assert slot.day == "Tuesday"
    assert slot.time == "10:00"
    assert slot.task_name == "Exercise"


def test_time_conflict_detected(planner):
    planner.add_timetable_slot("Monday", "09:00", "Study", "11:00")

    conflict = planner.find_time_conflict("Monday", "10:00", "12:00")

    assert conflict is not None
    assert conflict.task_name == "Study"


def test_no_time_conflict(planner):
    planner.add_timetable_slot("Monday", "09:00", "Study", "10:00")

    conflict = planner.find_time_conflict("Monday", "11:00", "12:00")

    assert conflict is None


def test_different_day_no_conflict(planner):
    planner.add_timetable_slot("Monday", "09:00", "Study", "10:00")

    conflict = planner.find_time_conflict("Tuesday", "09:00", "10:00")

    assert conflict is None


def test_exclude_event_from_conflict(planner):
    planner.add_timetable_slot("Monday", "09:00", "Study", "10:00")

    conflict = planner.find_time_conflict(
        "Monday",
        "09:00",
        "10:00",
        exclude_indices=[0],
    )

    assert conflict is None


def test_edit_task_empty_title(planner):
    planner.add_task("Study", "High")

    with pytest.raises(ValueError):
        planner.edit_task(1, "", "Medium")


def test_edit_task_invalid_priority(planner):
    planner.add_task("Study", "High")

    with pytest.raises(ValueError):
        planner.edit_task(1, "Study Python", "Urgent")


def test_edit_nonexistent_task(planner):
    with pytest.raises(ValueError):
        planner.edit_task(999, "Study", "High")
