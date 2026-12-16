class TimetableSlot:
    def __init__(self, time, task_name):
        self.time = time
        self.task_name = task_name

    def to_dict(self):
        return {"time": self.time, "task_name": self.task_name}

    @classmethod
    def from_dict(cls, data):
        return cls(data["time"], data["task_name"])
