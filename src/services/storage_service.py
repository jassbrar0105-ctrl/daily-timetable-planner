import json
import os

from src.models.task import Task
from src.models.timetable_slot import TimetableSlot


class StorageService:
    FILE_PATH = "data/planner_data.json"

    @classmethod
    def save(cls, planner):

        data = {
            "tasks": [task.to_dict() for task in planner.tasks],
            "timetable": [slot.to_dict() for slot in planner.timetable],
            "next_id": planner.next_id,
        }

        with open(cls.FILE_PATH, "w") as file:
            json.dump(data, file, indent=4)

    @classmethod
    def load(cls, planner):

        if not os.path.exists(cls.FILE_PATH):
            return

        with open(cls.FILE_PATH, "r") as file:
            data = json.load(file)

        planner.tasks = [Task.from_dict(task) for task in data["tasks"]]

        planner.timetable = [
            TimetableSlot.from_dict(slot) for slot in data["timetable"]
        ]

        planner.next_id = data["next_id"]
