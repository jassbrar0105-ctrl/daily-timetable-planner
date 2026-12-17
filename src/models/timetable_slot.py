from datetime import datetime


class TimetableSlot:
    """Represent a scheduled event on a particular weekday."""

    VALID_DAYS = (
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    )

    def __init__(
        self,
        day: str,
        time: str,
        task_name: str,
        end_time: str | None = None,
        series_id: str | None = None,
    ) -> None:
        """Initialise and validate a timetable event."""

        if day not in self.VALID_DAYS:
            raise ValueError("Invalid weekday.")

        if not isinstance(task_name, str) or not task_name.strip():
            raise ValueError("Event title cannot be empty.")

        if not isinstance(time, str):
            raise TypeError("Time must be a string.")

        self._validate_time(time)

        if end_time is not None:
            self._validate_time(end_time)

            if end_time <= time:
                raise ValueError("End time must be later than start time.")

        self.day = day
        self.time = time
        self.task_name = task_name.strip()
        self.end_time = end_time
        self.series_id = series_id

    @staticmethod
    def _validate_time(value: str) -> None:
        """Validate a time string in 24-hour HH:MM format."""

        if not isinstance(value, str):
            raise TypeError("Time must be a string.")

        try:
            parsed_time = datetime.strptime(value, "%H:%M")

            if parsed_time.strftime("%H:%M") != value:
                raise ValueError

        except ValueError:
            raise ValueError("Time must be in HH:MM 24-hour format.") from None

    def to_dict(self) -> dict:
        """Convert the event into a JSON-compatible dictionary."""

        return {
            "day": self.day,
            "time": self.time,
            "end_time": self.end_time,
            "task_name": self.task_name,
            "series_id": self.series_id,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "TimetableSlot":
        """Reconstruct an event from saved JSON data."""

        return cls(
            day=data.get("day", "Monday"),
            time=data["time"],
            task_name=data["task_name"],
            end_time=data.get("end_time"),
            series_id=data.get("series_id"),
        )
