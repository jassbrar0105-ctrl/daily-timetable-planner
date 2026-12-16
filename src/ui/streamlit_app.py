import streamlit as st
import sys
import os
from datetime import datetime

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from src.services.planner_service import PlannerService
from src.services.storage_service import StorageService

if "planner" not in st.session_state:
    planner = PlannerService()

    StorageService.load(planner)

    st.session_state.planner = planner

planner = st.session_state.planner

st.title("Daily Timetable Planner & Tracker")

# ---------------------------
# ADD TASK
# ---------------------------

task_title = st.text_input("Task Title", key="task_title")

priority = st.selectbox("Priority", ["High", "Medium", "Low"], key="priority")

if st.button("Add Task"):
    if not task_title.strip():
        st.error("Task title cannot be empty.")

    else:
        planner.add_task(task_title, priority)

        StorageService.save(planner)

        st.success("Task Added")

        st.rerun()

# ---------------------------
# TASK LIST
# ---------------------------

st.header("Tasks")

priority_order = {"High": 1, "Medium": 2, "Low": 3}

sorted_tasks = sorted(planner.tasks, key=lambda task: priority_order[task.priority])

for task in sorted_tasks:

    if task.completed:
        continue
    col1, col2, col3, col4, col5 = st.columns(5)

    col1.write(f"{task.title}")

    col2.write(f"{task.priority}")

    if col3.button("Edit", key=f"edit_task_{task.task_id}"):
        st.session_state.edit_task_id = task.task_id

    if col4.button("Complete", key=f"complete_{task.task_id}"):
        planner.complete_task(task.task_id)

        StorageService.save(planner)

        st.rerun()

    if col5.button("Delete", key=f"delete_{task.task_id}"):
        planner.delete_task(task.task_id)

        StorageService.save(planner)

        st.rerun()

if not any(
    not task.completed
    for task in planner.tasks
):

    st.info(
        "No pending tasks."
    )

# ---------------------------
# EDIT TASK
# ---------------------------

if "edit_task_id" in st.session_state:
    st.divider()

    st.subheader("Editing Task")

    task = next(
        (
            task
            for task in planner.tasks
            if task.task_id == st.session_state.edit_task_id
        ),
        None,
    )

    if task:
        edit_title = st.text_input(
            "Task Title", value=task.title, key="edit_task_title"
        )

        edit_priority = st.selectbox(
            "Priority",
            ["High", "Medium", "Low"],
            index=["High", "Medium", "Low"].index(task.priority),
            key="edit_priority",
        )

        col1, col2 = st.columns(2)

        if col1.button("Save Changes", key="save_task_changes"):
            if not edit_title.strip():
                st.error("Task title cannot be empty.")

                st.stop()

            planner.edit_task(task.task_id, edit_title, edit_priority)

            StorageService.save(planner)

            del st.session_state.edit_task_id

            st.success("Task Updated")

            st.rerun()

        if col2.button("Cancel", key="cancel_task_edit"):
            del st.session_state.edit_task_id

            st.rerun()

# ---------------------------
# ADD TIMETABLE SLOT
# ---------------------------

st.header("Add Timetable Slot")

time = st.text_input("Time (HH:MM)", key="slot_time")

activity = st.text_input("Activity", key="slot_activity")

if st.button("Add Timetable Slot"):
    try:
        datetime.strptime(time, "%H:%M")

        planner.add_timetable_slot(time, activity)

        StorageService.save(planner)

        st.success("Timetable Slot Added")

        st.rerun()

    except ValueError:
        st.error("Time must be in HH:MM format (24-hour clock)")

# ---------------------------
# TODAY'S SCHEDULE
# ---------------------------

st.header("Today's Schedule")

if len(planner.timetable) == 0:
    st.info("No schedule added yet.")

else:
    sorted_slots = sorted(enumerate(planner.timetable), key=lambda x: x[1].time)

    for index, slot in sorted_slots:
        col1, col2, col3 = st.columns([5, 1, 1])

        col1.write(f"{slot.time} - {slot.task_name}")

        if col2.button("Edit", key=f"edit_slot_{index}"):
            st.session_state.edit_index = index

        if col3.button("Delete", key=f"delete_slot_{index}"):
            planner.delete_timetable_slot(index)

            StorageService.save(planner)

            st.rerun()

# ---------------------------
# EDIT SCHEDULE SLOT
# ---------------------------

if "edit_index" in st.session_state:
    st.divider()

    st.subheader("Editing Schedule Slot")

    slot = planner.timetable[st.session_state.edit_index]

    edit_time = st.text_input("Time (HH:MM)", value=slot.time, key="edit_time")

    edit_activity = st.text_input("Activity", value=slot.task_name, key="edit_activity")

    col1, col2 = st.columns(2)

    if col1.button("Save Changes", key="save_slot_changes"):
        try:
            datetime.strptime(edit_time, "%H:%M")

        except ValueError:
            st.error("Time must be in HH:MM 24-hour format.")

            st.stop()

        planner.edit_timetable_slot(
            st.session_state.edit_index, edit_time, edit_activity
        )

        StorageService.save(planner)

        del st.session_state.edit_index

        st.success("Schedule Updated")

        st.rerun()

    if col2.button("Cancel", key="cancel_slot_edit"):
        del st.session_state.edit_index

        st.rerun()

