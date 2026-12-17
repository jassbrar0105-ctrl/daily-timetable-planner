class TimetableSlot:
    def __init__(self, day, time, task_name, end_time=None, series_id=None):
        self.day = day
        self.time = time
        self.task_name = task_name
        self.end_time = end_time
        self.series_id = series_id

    def to_dict(self):

        return {
            "day": self.day,
            "time": self.time,
            "end_time": self.end_time,
            "task_name": self.task_name,
            "series_id": self.series_id,
        }

    @classmethod
    def from_dict(cls, data):

        return cls(
            day=data.get("day", "Monday"),
            time=data["time"],
            task_name=data["task_name"],
            end_time=data.get("end_time"),
            series_id=data.get("series_id"),
        )
