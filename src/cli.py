"""Command-line launcher for the Daily Timetable Planner."""

import subprocess
import sys
from pathlib import Path


def main() -> int:
    """Launch the Streamlit application from the command line."""
    app_path = Path(__file__).resolve().parent / "ui" / "streamlit_app.py"

    return subprocess.call([sys.executable, "-m", "streamlit", "run", str(app_path)])


if __name__ == "__main__":
    raise SystemExit(main())
