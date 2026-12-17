import pytest

from src.models.task import Task


def test_create_task():
    task = Task(1, "Study Python", "High")

    assert task.task_id == 1
    assert task.title == "Study Python"
    assert task.priority == "High"
    assert task.completed is False


def test_empty_task_title():
    with pytest.raises(ValueError):
        Task(1, "", "High")


def test_invalid_priority():
    with pytest.raises(ValueError):
        Task(1, "Study Python", "Urgent")


def test_mark_task_completed():
    task = Task(1, "Complete assignment", "Medium")

    task.mark_completed()

    assert task.completed is True


def test_task_to_dict():
    task = Task(1, "Read book", "Low")

    result = task.to_dict()

    assert result["task_id"] == 1
    assert result["title"] == "Read book"
    assert result["priority"] == "Low"
    assert result["completed"] is False


def test_task_from_dict():
    data = {
        "task_id": 2,
        "title": "Exercise",
        "priority": "High",
        "completed": True,
    }

    task = Task.from_dict(data)

    assert task.task_id == 2
    assert task.title == "Exercise"
    assert task.priority == "High"
    assert task.completed is True
