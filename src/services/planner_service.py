from src.models.task import Task
from src.models.timetable_slot import TimetableSlot


class PlannerService:
    def __init__(self):
        self.tasks = []
        self.timetable = []
        self.next_id = 1

    def add_task(self, title, priority="Medium"):
        task = Task(self.next_id, title, priority)

        self.tasks.append(task)
        self.next_id += 1

    def delete_task(self, task_id):

        self.tasks = [task for task in self.tasks if task.task_id != task_id]

    def edit_task(
        self,
        task_id: int,
        new_title: str,
        new_priority: str,
    ) -> None:
        """Edit an existing task after validating its details."""

        if not isinstance(new_title, str) or not new_title.strip():
            raise ValueError("Task title cannot be empty.")

        if new_priority not in Task.VALID_PRIORITIES:
            raise ValueError("Priority must be High, Medium or Low.")

        for task in self.tasks:
            if task.task_id == task_id:
                task.title = new_title.strip()
                task.priority = new_priority
                return

        raise ValueError(f"Task with ID {task_id} was not found.")

    def complete_task(self, task_id):

        for task in self.tasks:
            if task.task_id == task_id:
                task.mark_completed()

    def add_timetable_slot(self, day, time, task_name, end_time=None, series_id=None):

        slot = TimetableSlot(
            day=day,
            time=time,
            task_name=task_name,
            end_time=end_time,
            series_id=series_id,
        )

        self.timetable.append(slot)

    def get_progress(self):

        if len(self.tasks) == 0:
            return 0

        completed = sum(task.completed for task in self.tasks)

        return round(completed / len(self.tasks) * 100, 2)

    def delete_timetable_slot(self, index):

        if 0 <= index < len(self.timetable):
            del self.timetable[index]

    def edit_timetable_slot(
        self,
        index: int,
        new_day: str,
        new_time: str,
        new_task: str,
        new_end_time: str | None = None,
    ) -> None:
        """Edit a timetable event after validating the new details."""
        if not 0 <= index < len(self.timetable):
            raise IndexError("Timetable event index is invalid.")

        existing_slot = self.timetable[index]

        end_time = new_end_time if new_end_time is not None else existing_slot.end_time

        updated_slot = TimetableSlot(
            day=new_day,
            time=new_time,
            task_name=new_task,
            end_time=end_time,
            series_id=existing_slot.series_id,
        )

        self.timetable[index] = updated_slot

    def find_time_conflict(
        self,
        day: str,
        start_time: str,
        end_time: str | None = None,
        exclude_indices: list[int] | None = None,
    ) -> TimetableSlot | None:
        """Return the first event that overlaps the requested time."""

        excluded = set(exclude_indices or [])

        def to_minutes(value: str) -> int:
            """Convert an HH:MM string into minutes after midnight."""
            hours, minutes = map(int, value.split(":"))
            return hours * 60 + minutes

        new_start = to_minutes(start_time)

        new_end = to_minutes(end_time) if end_time is not None else new_start + 1

        for index, slot in enumerate(self.timetable):
            if index in excluded:
                continue

            if slot.day != day:
                continue

            existing_start = to_minutes(slot.time)

            existing_end = (
                to_minutes(slot.end_time)
                if slot.end_time is not None
                else existing_start + 1
            )

            if new_start < existing_end and new_end > existing_start:
                return slot

        return None
