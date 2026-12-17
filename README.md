# Daily Timetable Planner

## Project Overview

Daily Timetable Planner is a Python-based application
developed using Streamlit.

The application helps users organise weekly schedules,
manage daily tasks, and avoid scheduling conflicts.

This project was developed as part of a Programming Lab
module evaluation.

## Features

### 1. Weekly Timetable
- View events organised by weekday.
- Create events with starting and ending times.
- Schedule events across multiple weekdays.
- Edit existing events.
- Delete individual or multiple occurrences.
- Detect overlapping events.

### 2. Task Management
- Create tasks.
- Assign High, Medium, or Low priority.
- Edit task information.
- Mark tasks as completed.
- Delete tasks.
- Organise pending tasks by priority.

### 3. Data Storage
- Save tasks and timetable events in JSON format.
- Automatically load previously saved data.
- Preserve task completion status.

### 4. Input Validation
- Prevent empty task titles.
- Validate task priorities.
- Validate weekdays and time formats.
- Reject invalid event durations.

## Technologies Used

- Python
- Streamlit
- JSON
- pytest
- pytest-cov
- Git and GitHub

## Project Architecture

The application separates its responsibilities into
three main components:

### Models
Contains the Task and TimetableSlot classes.

### Services
Contains business logic and JSON storage operations.

### User Interface
Contains the Streamlit application.

### Tests
Contains automated tests for models and services.

## Installation

### 1. Clone the repository

git clone https://github.com/jassbrar0105-ctrl/daily-timetable-planner.git

### 2. Navigate to the project

cd daily-timetable-planner

### 3. Create a virtual environment

python -m venv venv

### 4. Activate the environment (Windows)

venv\Scripts\activate

### 5. Install dependencies

python -m pip install -r requirements.txt

## Running the Application

Launch the Streamlit application from the project root:

```bash
python -m streamlit run src/ui/streamlit_app.py
```

Streamlit will provide a local URL for accessing the application in a web browser.

## Running Using the CLI Entry Point

The project provides an installable command-line entry point.

### Installation

Install the project:

```powershell
python -m pip install -e .
```

### Launch the Application

Run:

```powershell
daily-planner
```

The `daily-planner` command launches the Streamlit application.

The CLI launcher is implemented in `src/cli.py` and registered in `pyproject.toml` using `[project.scripts]`.

## Running Automated Tests

Run all automated tests:

```bash
python -m pytest tests/ -v
```

The project currently contains 38 automated tests.

All 36 tests passed in the latest verification.

## Measuring Test Coverage

Execute:

python -m pytest tests/ --cov=src.models --cov=src.services --cov-report=term-missing

### Testing Results

- Automated tests: 36
- Passing tests: 36
- Models and services statement coverage: 96%
- Code quality: Ruff checks passed
- Python package: Successfully built

Note: Coverage excludes the Streamlit user interface.

## Data Persistence

Application data is stored in:

data/planner_data.json

The application uses JSON serialisation to save
and reconstruct tasks and timetable events.

## Future Improvements

- Calendar export functionality.
- Additional scheduling options.
- Notifications and reminders.
- Enhanced reporting and statistics.

## Author

Jaspreet Kaur Brar

Programming Lab Project