class Task:
    """Represent a task with a title, priority and completion status."""

    VALID_PRIORITIES = ("High", "Medium", "Low")

    def __init__(self, task_id: int, title: str, priority: str = "Medium") -> None:
        """Initialise a task with its ID, title and priority."""

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Task title cannot be empty.")

        if priority not in self.VALID_PRIORITIES:
            raise ValueError("Priority must be High, Medium or Low.")

        self.task_id: int = task_id
        self.title: str = title.strip()
        self.priority: str = priority
        self.completed: bool = False

    def mark_completed(self) -> None:
        """Mark the task as completed."""
        self.completed = True

    def to_dict(self) -> dict:
        """Convert the task object into a JSON-compatible dictionary."""

        return {
            "task_id": self.task_id,
            "title": self.title,
            "priority": self.priority,
            "completed": self.completed,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Reconstruct a task object from saved dictionary data."""

        task = cls(
            task_id=data["task_id"],
            title=data["title"],
            priority=data.get("priority", "Medium"),
        )

        task.completed = data.get("completed", False)

        return task
