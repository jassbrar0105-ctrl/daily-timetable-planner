import logging
import os
import sys
from datetime import date, timedelta
from datetime import time as dt_time
from html import escape

import streamlit as st

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from src.services.planner_service import PlannerService
from src.services.storage_service import StorageService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
st.set_page_config(page_title="Weekly Planner", layout="wide")

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

PRIORITIES = ["High", "Medium", "Low"]

# --------------------------------
# INITIALISE APPLICATION
# --------------------------------

if "planner" not in st.session_state:
    planner = PlannerService()

    try:
        StorageService.load(planner)

    except (OSError, ValueError, TypeError, KeyError):
        st.error(
            "Unable to load your saved planner data. "
            "Please check the data file before continuing."
        )
        st.stop()

    st.session_state.planner = planner

planner = st.session_state.planner

if "dialog_action" not in st.session_state:
    st.session_state.dialog_action = None

if "dialog_index" not in st.session_state:
    st.session_state.dialog_index = None

if "wizard_step" not in st.session_state:
    st.session_state.wizard_step = 1

if "event_draft" not in st.session_state:
    st.session_state.event_draft = {}

if "task_draft" not in st.session_state:
    st.session_state.task_draft = {}


def save_data():
    StorageService.save(planner)


def open_dialog(action, index=None):
    clear_edit_draft()
    st.session_state.dialog_action = action
    st.session_state.dialog_index = index
    st.session_state.wizard_step = 1

    if action == "create_event":
        st.session_state.event_draft = {}

    if action == "create_task":
        st.session_state.task_draft = {}


def close_dialog():
    clear_edit_draft()
    st.session_state.dialog_action = None
    st.session_state.dialog_index = None
    st.session_state.wizard_step = 1
    st.rerun()


def valid_title(title):
    return bool(title.strip())


# --------------------------------
# TEMPORARY EDITING
# --------------------------------


def update_draft(field, widget_key):
    st.session_state.edit_draft[field] = st.session_state[widget_key]


def start_edit_draft(kind, values):
    if st.session_state.get("edit_draft_kind") != kind:
        st.session_state.edit_draft = values.copy()
        st.session_state.edit_draft_kind = kind
        st.session_state.edit_version = st.session_state.get("edit_version", 0) + 1


def clear_edit_draft():
    st.session_state.edit_draft_kind = None
    st.session_state.edit_draft = {}


def valid_duration(start_time, end_time):
    if start_time is None:
        return False

    if end_time is None:
        return True

    return start_time < end_time


# --------------------------------
# CREATE AND EDIT POP-UP
# --------------------------------


@st.dialog("Planner", width="medium", dismissible=False)
def planner_dialog():

    action = st.session_state.dialog_action
    step = st.session_state.wizard_step

    # --------------------------------
    # CREATE EVENT
    # --------------------------------

    if action == "create_event":
        import uuid

        draft = st.session_state.event_draft
        st.subheader(f"Create Event - Step {step} of 3")

        # STEP 1: TITLE
        if step == 1:
            title = st.text_input(
                "Event Title", value=draft.get("title", ""), key="event_title_input"
            )

            col1, col2 = st.columns(2)

            if col1.button("Next", key="event_title_next"):
                if not valid_title(title):
                    st.error("Event title cannot be empty.")

                else:
                    draft["title"] = title.strip()
                    st.session_state.wizard_step = 2
                    st.rerun()

            if col2.button("Cancel", key="cancel_event_step1"):
                close_dialog()

        # STEP 2: START AND END TIME
        elif step == 2:
            start_value = st.time_input(
                "Start Time",
                value=draft.get("start_time", dt_time(9, 0)),
                key="event_start_input",
            )

            has_end_time = st.checkbox(
                "Specify an end time",
                value=draft.get("end_time") is not None,
                key="event_has_end_time",
            )

            end_value = None

            if has_end_time:
                end_value = st.time_input(
                    "End Time",
                    value=draft.get("end_time") or dt_time(10, 0),
                    key="event_end_input",
                )

            col1, col2, col3 = st.columns(3)

            if col1.button("Back", key="event_time_back"):
                st.session_state.wizard_step = 1
                st.rerun()

            if col2.button("Next", key="event_time_next"):
                if not valid_duration(start_value, end_value):
                    st.error("End time must be later than start time.")

                else:
                    draft["start_time"] = start_value
                    draft["end_time"] = end_value

                    st.session_state.wizard_step = 3
                    st.rerun()

            if col3.button("Cancel", key="cancel_event_step2"):
                close_dialog()

        # STEP 3: SELECT DAYS
        elif step == 3:
            start_time = draft["start_time"].strftime("%H:%M")

            end_time = (
                draft["end_time"].strftime("%H:%M")
                if draft.get("end_time") is not None
                else None
            )

            # Find weekdays without scheduling conflicts.
            available_days = []

            for day in DAYS:
                conflict = planner.find_time_conflict(day, start_time, end_time)

                if conflict is None:
                    available_days.append(day)

            previously_selected = [
                day for day in draft.get("days", []) if day in available_days
            ]

            selected_days = st.multiselect(
                "Select Available Days",
                available_days,
                default=previously_selected,
                key="event_days_input",
            )

            unavailable_days = [day for day in DAYS if day not in available_days]

            if unavailable_days:
                st.caption("Unavailable days: " + ", ".join(unavailable_days))

            col1, col2, col3 = st.columns(3)

            if col1.button("Back", key="event_days_back"):
                draft["days"] = selected_days
                st.session_state.wizard_step = 2
                st.rerun()

            if col2.button("Create Event", key="create_event_button", type="primary"):
                if not selected_days:
                    st.error("Select at least one day.")

                else:
                    start_time = draft["start_time"].strftime("%H:%M")

                    end_time = (
                        draft["end_time"].strftime("%H:%M")
                        if draft.get("end_time") is not None
                        else None
                    )
                    conflicts = []

                    for day in selected_days:
                        conflict = planner.find_time_conflict(day, start_time, end_time)

                        if conflict is not None:
                            conflicts.append(
                                f"{day}: "
                                f"{conflict.task_name} "
                                f"({conflict.time} - "
                                f"{conflict.end_time})"
                            )

                    if conflicts:
                        st.error("The event overlaps existing events:")

                        for conflict in conflicts:
                            st.write(conflict)

                    else:
                        series_id = str(uuid.uuid4())

                        for day in selected_days:
                            planner.add_timetable_slot(
                                day=day,
                                time=start_time,
                                task_name=draft["title"],
                                end_time=end_time,
                                series_id=series_id,
                            )

                        save_data()
                        close_dialog()

            if col3.button("Cancel", key="cancel_event_step3"):
                close_dialog()

    # --------------------------------
    # CREATE TASK
    # --------------------------------

    elif action == "create_task":
        draft = st.session_state.task_draft

        st.subheader(f"Create Task - Step {step} of 2")

        if step == 1:
            title = st.text_input(
                "Task Title", value=draft.get("title", ""), key="task_title_input"
            )

            col1, col2 = st.columns(2)

            if col1.button("Next", key="task_title_next"):
                if not valid_title(title):
                    st.error("Task title cannot be empty.")

                else:
                    draft["title"] = title.strip()
                    st.session_state.wizard_step = 2
                    st.rerun()

            if col2.button("Cancel", key="cancel_task_step1"):
                close_dialog()

        elif step == 2:
            priority = st.selectbox("Priority", PRIORITIES, key="task_priority_input")

            col1, col2, col3 = st.columns(3)

            if col1.button("Back", key="task_priority_back"):
                st.session_state.wizard_step = 1
                st.rerun()

            if col2.button("Create Task", key="create_task_button", type="primary"):
                title = draft.get("title", "")

                if not valid_title(title):
                    st.error("Task title is missing.")
                    st.session_state.wizard_step = 1
                    st.rerun()

                else:
                    planner.add_task(title, priority)

                    save_data()
                    close_dialog()

            if col3.button("Cancel", key="cancel_task_step2"):
                close_dialog()

    # --------------------------------
    # EVENT OPTIONS
    # --------------------------------

    elif action == "event_options":
        index = st.session_state.dialog_index

        if not 0 <= index < len(planner.timetable):
            close_dialog()

        slot = planner.timetable[index]
        st.subheader(slot.task_name)
        st.write(f"Day: {slot.day}")
        time_label = slot.time

        if slot.end_time is not None:
            time_label += f" - {slot.end_time}"

        st.write(f"Time: {time_label}")
        st.divider()
        col1, col2, col3 = st.columns(3)

        if col1.button("Edit Event", key="open_event_editor"):
            st.session_state.dialog_action = "edit_event"
            st.rerun()

        if col2.button("Delete Event", key="open_delete_confirmation"):
            st.session_state.dialog_action = "delete_event"
            st.rerun()

        if col3.button("Cancel", key="cancel_event_details"):
            close_dialog()

    # --------------------------------
    # DELETE EVENT
    # --------------------------------

    elif action == "delete_event":
        index = st.session_state.dialog_index

        if not 0 <= index < len(planner.timetable):
            close_dialog()

        slot = planner.timetable[index]

        st.subheader("Delete Event")

        st.write(f"Event: {slot.task_name}")

        # Find occurrences of the same event
        if slot.series_id is not None:
            related_indices = [
                i
                for i, item in enumerate(planner.timetable)
                if item.series_id == slot.series_id
            ]

        else:
            related_indices = [index]

        available_days = [
            day
            for day in DAYS
            if any(planner.timetable[i].day == day for i in related_indices)
        ]

        selected_days = st.multiselect(
            "Select days to delete the event from",
            available_days,
            default=[slot.day],
            key=f"delete_days_{index}",
        )

        col1, col2 = st.columns(2)

        if col1.button("Delete Selected", key="confirm_event_delete", type="primary"):
            if not selected_days:
                st.error("Select at least one day.")

            else:
                indices_to_delete = [
                    i
                    for i in related_indices
                    if planner.timetable[i].day in selected_days
                ]

                for i in sorted(indices_to_delete, reverse=True):
                    planner.delete_timetable_slot(i)

                save_data()
                close_dialog()

        if col2.button("Cancel", key="cancel_event_delete"):
            st.session_state.dialog_action = "event_options"
            st.rerun()

    # --------------------------------
    # EDIT EVENT
    # --------------------------------

    elif action == "edit_event":
        index = st.session_state.dialog_index

        if not 0 <= index < len(planner.timetable):
            close_dialog()

        slot = planner.timetable[index]

        if slot.series_id is not None:
            related_indices = [
                i
                for i, item in enumerate(planner.timetable)
                if item.series_id == slot.series_id
            ]

        else:
            related_indices = [index]

        current_days = [
            day
            for day in DAYS
            if any(planner.timetable[i].day == day for i in related_indices)
        ]

        start_edit_draft(
            ("event", index),
            {
                "title": slot.task_name,
                "start": slot.time,
                "end": slot.end_time,
                "days": current_days,
            },
        )

        draft = st.session_state.edit_draft
        version = st.session_state.edit_version

        st.subheader("Edit Event")

        choice = st.radio(
            "What would you like to edit?",
            ["Title", "Time", "Days"],
            key=f"event_choice_{version}",
        )

        # EDIT TITLE
        if choice == "Title":
            key = f"event_title_{version}"

            st.text_input(
                "Event Title",
                value=draft["title"],
                key=key,
                on_change=update_draft,
                args=("title", key),
            )

        # EDIT TIME
        elif choice == "Time":
            start_hour, start_minute = map(int, draft["start"].split(":"))
            start_key = f"event_start_{version}"
            selected_start = st.time_input(
                "Start Time", value=dt_time(start_hour, start_minute), key=start_key
            )

            has_end = st.checkbox(
                "Specify an end time",
                value=draft["end"] is not None,
                key=f"event_has_end_{version}",
            )

            selected_end = None

            if has_end:
                if draft["end"] is not None:
                    end_hour, end_minute = map(int, draft["end"].split(":"))
                    default_end = dt_time(end_hour, end_minute)

                else:
                    default_end = dt_time(10, 0)

                selected_end = st.time_input(
                    "End Time", value=default_end, key=f"event_end_{version}"
                )

            draft["start"] = selected_start.strftime("%H:%M")
            draft["end"] = (
                selected_end.strftime("%H:%M") if selected_end is not None else None
            )

        # EDIT DAYS
        elif choice == "Days":
            key = f"event_days_{version}"

            st.multiselect(
                "Select Days",
                DAYS,
                default=draft["days"],
                key=key,
                on_change=update_draft,
                args=("days", key),
            )

        st.caption("Changes are saved when you select Save Changes.")
        col1, col2 = st.columns(2)

        # FINAL SAVE
        if col1.button("Save Changes", key="save_event_changes", type="primary"):
            new_title = draft["title"].strip()
            new_start = draft["start"]
            new_end = draft["end"]
            new_days = draft["days"]

            if not new_title:
                st.error("Event title cannot be empty.")

            elif not valid_duration(new_start, new_end):
                st.error("End time must be later than start time.")

            elif not new_days:
                st.error("Select at least one day.")

            else:
                conflicts = []
                for day in new_days:
                    conflict = planner.find_time_conflict(
                        day, new_start, new_end, exclude_indices=related_indices
                    )

                    if conflict is not None:
                        conflicts.append(f"{day}: {conflict.task_name}")

                if conflicts:
                    st.error("The event overlaps existing events.")

                    for conflict in conflicts:
                        st.write(conflict)

                else:
                    import uuid

                    series_id = slot.series_id or str(uuid.uuid4())

                    # Remove old occurrences
                    for i in sorted(related_indices, reverse=True):
                        planner.delete_timetable_slot(i)

                    # Create updated occurrences
                    for day in new_days:
                        planner.add_timetable_slot(
                            day=day,
                            time=new_start,
                            task_name=new_title,
                            end_time=new_end,
                            series_id=series_id,
                        )
                    save_data()
                    close_dialog()

        # CANCEL
        if col2.button("Cancel", key="cancel_event_edit"):
            clear_edit_draft()
            st.session_state.dialog_action = "event_options"
            st.rerun()

    # --------------------------------
    # EDIT TASK
    # --------------------------------

    elif action == "edit_task":
        task_id = st.session_state.dialog_index
        task = next((item for item in planner.tasks if item.task_id == task_id), None)

        if task is None:
            close_dialog()

        start_edit_draft(
            ("task", task_id), {"title": task.title, "priority": task.priority}
        )

        draft = st.session_state.edit_draft
        version = st.session_state.edit_version

        st.subheader("Edit Task")

        choice = st.radio(
            "What would you like to edit?",
            ["Title", "Priority"],
            key=f"task_choice_{version}",
        )

        # EDIT TITLE
        if choice == "Title":
            key = f"task_title_{version}"

            st.text_input(
                "Task Title",
                value=draft["title"],
                key=key,
                on_change=update_draft,
                args=("title", key),
            )

        # EDIT PRIORITY
        elif choice == "Priority":
            key = f"task_priority_{version}"

            st.selectbox(
                "Priority",
                PRIORITIES,
                index=PRIORITIES.index(draft["priority"]),
                key=key,
                on_change=update_draft,
                args=("priority", key),
            )

        st.caption("Changes are saved when you select Save Changes.")
        col1, col2 = st.columns(2)

        # FINAL SAVE
        if col1.button("Save Changes", key="save_task_changes", type="primary"):
            new_title = draft["title"].strip()
            new_priority = draft["priority"]

            if not new_title:
                st.error("Task title cannot be empty.")

            else:
                planner.edit_task(task.task_id, new_title, new_priority)

                save_data()
                close_dialog()

        # CANCEL
        if col2.button("Cancel", key="cancel_task_edit"):
            close_dialog()


# --------------------------------
# WEEKLY TIMETABLE
# --------------------------------

st.title("Weekly Planner")
st.header("Timetable")


def time_to_minutes(value):
    """Convert a 24-hour time string into minutes."""
    hours, minutes = map(int, value.split(":"))
    return hours * 60 + minutes


def format_minutes(value):
    """Convert minutes into HH:MM format."""
    return f"{value // 60:02d}:{value % 60:02d}"


events = []

for index, slot in enumerate(planner.timetable):
    start = time_to_minutes(slot.time)

    if slot.end_time:
        end = time_to_minutes(slot.end_time)
    else:
        end = min(start + 30, 1440)

    events.append(
        {
            "index": index,
            "day": slot.day,
            "title": slot.task_name,
            "start": start,
            "end": end,
        }
    )


if not events:
    st.info("No events scheduled.")

else:
    # Collect meaningful time boundaries.
    boundaries = sorted(
        {minute for event in events for minute in (event["start"], event["end"])}
    )

    # Compress gaps that contain no events.
    row_heights = []

    for start, end in zip(boundaries, boundaries[1:]):
        occupied = any(
            event["start"] < end and event["end"] > start for event in events
        )

        if occupied:
            height = max(40, (end - start) * 0.6)
        else:
            height = 12

        row_heights.append(height)

    grid_rows = " ".join(f"{height}px" for height in row_heights)

    html_parts = [
        """
        <style>

        /* MAIN TIMETABLE GRID */

        .planner-grid {
            display: grid;
            grid-template-columns: 75px repeat(7, minmax(0, 1fr));
            gap: 0;
            width: 100%;
            color: inherit;
        }

        /* WEEKDAY HEADINGS */

        .planner-header {
            font-weight: 700;
            padding: 10px 5px;
            text-align: center;
            border-bottom: 1px solid #555;
            color: inherit;
        }

        /* TIME LABELS */

        .planner-time {
            font-weight: 600;
            font-size: 14px;
            padding: 5px;
            color: inherit;
            align-self: start;
            transform: translateY(-50%);
        }

        .planner-time.first-time {
            transform: translateY(0);
        }

        /* EVENT TILES */

        .planner-grid .planner-event {
            display: flex;
            flex-direction: column;
            justify-content: center;

            padding: 10px;
            margin: 1px 3px;

            align-self: stretch;
            box-sizing: border-box;

            background-color: #101D21;
            border: 1px solid #293B40;
            border-radius: 11px;

            color: #ffffff;
            text-decoration: none;

            overflow: hidden;
            min-width: 0;
            min-height: 0;

            font-size: 13px;
            transition: background-color 0.2s ease;
        }

        /* EVENT HOVER EFFECT */

        .planner-grid .planner-event:hover {
            background-color: #1A3036;
            border-color: #3B5960;
            color: #ffffff;
            text-decoration: none;
        }

        /* EVENT TITLE */

        .planner-event-title {
            font-weight: 600;
            overflow-wrap: anywhere;
        }

        /* EVENT TIME */

        .planner-event-time {
            font-size: 11px;
            color: #cccccc;
            margin-top: 5px;
        }

        /* SMALL SCREEN SUPPORT */

        @media (max-width: 650px) {
            .planner-grid {
                grid-template-columns:
                    48px repeat(7, minmax(0, 1fr));
            }

            .planner-grid .planner-event {
                padding: 3px;
                margin: 1px;
                font-size: 10px;
            }

            .planner-event-time {
                font-size: 9px;
            }
        }

        </style>
        """
    ]

    html_parts.append(
        '<div class="planner-grid" style="grid-template-rows: 45px ' + grid_rows + ';">'
    )

    # Column headings.
    html_parts.append(
        '<div class="planner-header" style="grid-column:1;grid-row:1;">Time</div>'
    )

    for day_index, day in enumerate(DAYS):
        today = date.today()
        monday = today - timedelta(days=today.weekday())

        event_date = monday + timedelta(days=day_index)

        day_label = f"{day[:3]} {event_date.strftime('%d/%m')}"

        html_parts.append(
            f'<div class="planner-header" '
            f'style="grid-column:{day_index + 2};'
            f'grid-row:1;">{escape(day_label)}</div>'
        )

    # Display time labels for occupied periods.
    for row_index, (start, end) in enumerate(zip(boundaries, boundaries[1:])):
        occupied = any(
            event["start"] < end and event["end"] > start for event in events
        )

        if occupied:
            time_class = "planner-time first-time" if row_index == 0 else "planner-time"
            html_parts.append(
                f'<div class="{time_class}" '
                f'style="grid-column:1;'
                f'grid-row:{row_index + 2};">'
                f"{format_minutes(start)}</div>"
            )

    # Display the final ending time.
    final_time = boundaries[-1]

    time_class = "planner-time first-time" if row_index == 0 else "planner-time"

    html_parts.append(
        f'<div class="{time_class}" '
        f'style="grid-column:1;'
        f'grid-row:{row_index + 2};">'
        f"{format_minutes(start)}</div>"
    )

    # Show the final ending time.
    final_time = boundaries[-1]

    html_parts.append(
        f'<div class="planner-time" '
        f'style="grid-column:1;'
        f"grid-row:{len(boundaries)};"
        f"align-self:end;"
        f'transform:translateY(75%);">'
        f"{format_minutes(final_time)}</div>"
    )

    # Draw events spanning their full duration.
    for event in events:
        start_row = boundaries.index(event["start"]) + 2
        end_row = boundaries.index(event["end"]) + 2
        column = DAYS.index(event["day"]) + 2

        title = escape(event["title"])

        time_label = (
            f"{format_minutes(event['start'])} - {format_minutes(event['end'])}"
        )

        html_parts.append(
            f'<a class="planner-event" '
            f'href="?planner_event={event["index"]}" '
            f'target="_self" '
            f'style="grid-column:{column};'
            f'grid-row:{start_row}/{end_row};">'
            f'<span class="planner-event-title">'
            f"{title}</span>"
            f'<span class="planner-event-time">'
            f"{time_label}</span>"
            f"</a>"
        )

    html_parts.append("</div>")

    st.html("".join(html_parts))


st.divider()

if st.button("+ Add Event", key="add_event_button"):
    open_dialog("create_event")

# --------------------------------
# TASKS
# --------------------------------

st.header("Tasks")
priority_order = {"High": 1, "Medium": 2, "Low": 3}

pending_tasks = sorted(
    [task for task in planner.tasks if not task.completed],
    key=lambda task: priority_order.get(task.priority, 99),
)

if not pending_tasks:
    st.info("No tasks remaining.")

for task in pending_tasks:
    with st.container(border=True):
        col1, col2, col3, col4, col5 = st.columns([3, 1.5, 1, 1.3, 1])

        col1.write(task.title)
        col2.write(task.priority)

        if col3.button("Edit", key=f"edit_task_{task.task_id}"):
            open_dialog("edit_task", task.task_id)

        if col4.button("Complete", key=f"complete_task_{task.task_id}"):
            planner.complete_task(task.task_id)

            save_data()
            st.rerun()

        if col5.button("Delete", key=f"delete_task_{task.task_id}"):
            planner.delete_task(task.task_id)

            save_data()
            st.rerun()

st.write("")

if st.button("+ Add Task", key="add_task_button"):
    open_dialog("create_task")

# --------------------------------
# DISPLAY POP-UP
# --------------------------------

selected_event = st.query_params.get("planner_event")

if selected_event is not None:
    st.query_params.clear()

    try:
        selected_index = int(selected_event)
    except (ValueError, TypeError):
        selected_index = -1

    if 0 <= selected_index < len(planner.timetable):
        open_dialog("event_options", selected_index)

if st.session_state.dialog_action is not None:
    planner_dialog()
