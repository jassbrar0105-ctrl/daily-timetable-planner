class Task:
    def __init__(self, task_id, title, priority="Medium"):
        self.task_id = task_id
        self.title = title
        self.priority = priority
        self.completed = False

    def mark_completed(self):
        self.completed = True

    def to_dict(self):
        return {
            "task_id": self.task_id,
            "title": self.title,
            "priority": self.priority,
            "completed": self.completed,
        }

    @classmethod
    def from_dict(cls, data):
        task = cls(data["task_id"], data["title"], data["priority"])
        task.completed = data["completed"]
        return task
