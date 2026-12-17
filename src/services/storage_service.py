import json
import logging
import os

from src.models.task import Task
from src.models.timetable_slot import TimetableSlot

logger = logging.getLogger(__name__)


class StorageService:
    FILE_PATH = "data/planner_data.json"

    @classmethod
    def save(cls, planner):
        """Save planner data to a JSON file."""

        data = {
            "tasks": [task.to_dict() for task in planner.tasks],
            "timetable": [slot.to_dict() for slot in planner.timetable],
            "next_id": planner.next_id,
        }

        logger.debug("Preparing planner data for saving.")

        try:
            directory = os.path.dirname(cls.FILE_PATH)

            if directory:
                os.makedirs(directory, exist_ok=True)

            with open(cls.FILE_PATH, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4)

            logger.info("Planner data saved successfully.")
        except OSError:
            logger.exception("Failed to save planner data.")
            raise

    @classmethod
    def load(cls, planner):
        """Load saved planner data from a JSON file."""

        if not os.path.exists(cls.FILE_PATH):
            logger.warning("Planner data file does not exist.")
            return

        logger.debug("Loading planner data.")

        try:
            with open(cls.FILE_PATH, "r", encoding="utf-8") as file:
                data = json.load(file)

            tasks = [Task.from_dict(task) for task in data["tasks"]]

            timetable = [TimetableSlot.from_dict(slot) for slot in data["timetable"]]

            next_id = data["next_id"]

        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError):
            logger.exception("Failed to load planner data.")
            raise

        planner.tasks = tasks
        planner.timetable = timetable
        planner.next_id = next_id

        logger.info("Planner data loaded successfully.")
