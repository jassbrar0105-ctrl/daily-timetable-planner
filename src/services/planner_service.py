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

    def edit_task(self, task_id, new_title, new_priority):

        for task in self.tasks:
            if task.task_id == task_id:
                task.title = new_title
                task.priority = new_priority

    def complete_task(self, task_id):

        for task in self.tasks:
            if task.task_id == task_id:
                task.mark_completed()

    def add_timetable_slot(self, time, task_name):

        slot = TimetableSlot(time, task_name)

        self.timetable.append(slot)

    def get_progress(self):

        if len(self.tasks) == 0:
            return 0

        completed = sum(task.completed for task in self.tasks)

        return round(completed / len(self.tasks) * 100, 2)

    def delete_timetable_slot(self, index):

        if 0 <= index < len(self.timetable):
            del self.timetable[index]

    def edit_timetable_slot(self, index, new_time, new_task):

        if 0 <= index < len(self.timetable):
            self.timetable[index].time = new_time
            self.timetable[index].task_name = new_task
