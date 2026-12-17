import json

import pytest

from src.services.planner_service import PlannerService
from src.services.storage_service import StorageService


@pytest.fixture
def temporary_storage(tmp_path, monkeypatch):
    """Use a temporary JSON file instead of real application data."""
    file_path = tmp_path / "planner_data.json"
    monkeypatch.setattr(StorageService, "FILE_PATH", str(file_path))
    return file_path


def test_save_data(temporary_storage):
    planner = PlannerService()
    planner.add_task("Study Python", "High")

    StorageService.save(planner)

    assert temporary_storage.exists()

    with open(temporary_storage, "r", encoding="utf-8") as file:
        data = json.load(file)

    assert len(data["tasks"]) == 1
    assert data["tasks"][0]["title"] == "Study Python"


def test_load_data(temporary_storage):
    planner = PlannerService()
    planner.add_task("Complete assignment", "Medium")

    StorageService.save(planner)

    new_planner = PlannerService()
    StorageService.load(new_planner)

    assert len(new_planner.tasks) == 1
    assert new_planner.tasks[0].title == "Complete assignment"


def test_save_and_load_timetable(temporary_storage):
    planner = PlannerService()

    planner.add_timetable_slot("Monday", "09:00", "Programming Lab", "10:00")

    StorageService.save(planner)

    new_planner = PlannerService()
    StorageService.load(new_planner)

    assert len(new_planner.timetable) == 1
    assert new_planner.timetable[0].day == "Monday"
    assert new_planner.timetable[0].task_name == "Programming Lab"


def test_load_missing_file(temporary_storage):
    planner = PlannerService()

    StorageService.load(planner)

    assert planner.tasks == []
    assert planner.timetable == []


def test_preserve_completed_task(temporary_storage):
    planner = PlannerService()

    planner.add_task("Finish project", "High")
    planner.complete_task(1)

    StorageService.save(planner)

    new_planner = PlannerService()
    StorageService.load(new_planner)

    assert new_planner.tasks[0].completed is True


def test_preserve_next_id(temporary_storage):
    planner = PlannerService()
    planner.add_task("First task")

    StorageService.save(planner)

    new_planner = PlannerService()
    StorageService.load(new_planner)

    assert new_planner.next_id == 2


def test_load_corrupted_json(temporary_storage):
    """Verify that invalid JSON raises an appropriate error."""

    temporary_storage.write_text("{invalid json}", encoding="utf-8")

    planner = PlannerService()

    with pytest.raises(json.JSONDecodeError):
        StorageService.load(planner)

    assert planner.tasks == []
    assert planner.timetable == []


def test_save_creates_missing_directory(tmp_path, monkeypatch):
    """Verify that saving automatically creates a missing directory."""
    nested_directory = tmp_path / "new_data"
    file_path = nested_directory / "planner_data.json"

    monkeypatch.setattr(StorageService, "FILE_PATH", str(file_path))

    planner = PlannerService()
    planner.add_task("Study Python", "High")

    StorageService.save(planner)

    assert nested_directory.is_dir()
    assert file_path.is_file()

    with open(file_path, "r", encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data["tasks"][0]["title"] == "Study Python"
