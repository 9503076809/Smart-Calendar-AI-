
import streamlit as st
import calendar
import os
import pandas as pd

from datetime import date, datetime, time, timedelta
from festivals import festivals

from task_database import (
    create_table,
    add_task as db_add_task,
    get_tasks,
    update_task as db_update_task,
    delete_task as db_delete_task
)

# DATABASE
create_table()

# PAGE SETTINGS
st.set_page_config(
    page_title="Smart Calendar AI",
    page_icon="📅",
    layout="wide"
)

today = date.today()

if "selected_date" not in st.session_state:
    st.session_state.selected_date = today

# HELPER FUNCTIONS
def convert_date(value):
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def convert_time(value):
    if isinstance(value, time):
        return value
    return time.fromisoformat(str(value))


# MAIN TITLE
st.title("📅 Smart Calendar AI")
st.subheader("AI-Powered Festival Calendar & Data Analytics Dashboard")

# SIDEBAR
st.sidebar.title("📅 Smart Calendar AI")
st.sidebar.write("Welcome to your Smart Calendar!")

page = st.sidebar.radio(
    "Select Dashboard",
    [
        "Dashboard",
        "Festival Calendar",
        "Analytics",
        "Task Planner",
        "AI Suggestions"
    ]
)

st.sidebar.markdown("---")
st.sidebar.write("Today:", today.strftime("%d-%m-%Y"))


# =====================================
# DASHBOARD
# =====================================

if page == "Dashboard":

    st.header("📊 Dashboard Overview")

    total_festivals = len(festivals)

    upcoming_festivals = [
        event for event in festivals
        if event["date"] >= today
    ]

    total_categories = len(
        set(event["category"] for event in festivals)
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Festivals", total_festivals)
    col2.metric("Upcoming Festivals", len(upcoming_festivals))
    col3.metric("Categories", total_categories)

    st.markdown("---")

    st.subheader("🎉 Upcoming Festivals")

    upcoming_festivals = sorted(
        upcoming_festivals,
        key=lambda x: x["date"]
    )

    for event in upcoming_festivals[:5]:

        st.write(
            f"🎊 **{event['name']}** - "
            f"{event['date'].strftime('%d-%m-%Y')}"
        )

    st.markdown("---")

    st.subheader("📋 Project Information")

    st.write("Smart Calendar AI helps you to:")
    st.write("✅ Manage personal tasks")
    st.write("✅ View Indian festivals")
    st.write("✅ Plan monthly schedules")
    st.write("✅ Get task notifications")
    st.write("✅ Analyse productivity")


# =====================================
# FESTIVAL CALENDAR
# =====================================

elif page == "Festival Calendar":

    st.header("🎉 Indian Festival Calendar")

    col1, col2 = st.columns(2)

    with col1:
        year = st.selectbox(
            "Select Year",
            list(range(2026, 2036)),
            index=0
        )

    with col2:
        month = st.selectbox(
            "Select Month",
            list(range(1, 13)),
            format_func=lambda x: calendar.month_name[x],
            index=today.month - 1
        )

    st.markdown("---")

    st.subheader(
        f"📅 {calendar.month_name[month]} {year}"
    )

    month_calendar = calendar.monthcalendar(year, month)

    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    header_cols = st.columns(7)

    for i, day_name in enumerate(days):
        header_cols[i].markdown(f"**{day_name}**")

    for week in month_calendar:

        cols = st.columns(7)

        for i, day in enumerate(week):

            if day == 0:
                cols[i].write(" ")

            else:
                selected_day = date(year, month, day)

                has_festival = any(
                    event["date"] == selected_day
                    for event in festivals
                )

                label = f"🎉 {day}" if has_festival else str(day)

                if cols[i].button(
                    label,
                    key=f"date_{year}_{month}_{day}",
                    use_container_width=True
                ):
                    st.session_state.selected_date = selected_day

    st.markdown("---")

    # SELECTED DATE DETAILS

    selected_date = st.session_state.selected_date

    st.subheader("🎊 Festival Details")

    if (
        selected_date
        and selected_date.year == year
        and selected_date.month == month
    ):

        selected_events = [
            event for event in festivals
            if event["date"] == selected_date
        ]

        st.write("Selected Date:", selected_date)
        st.write("Matching Festival Count:", len(selected_events))

        if selected_events:

            for event in selected_events:

                st.markdown("### 🎉 " + event["name"])

                st.write("📅 Date:", event["date"])
                st.write("🏷️ Category:", event["category"])

                st.write("📖 Festival Information:")

                st.info(
                    event.get(
                        "description",
                        "No description available."
                    )
                )

                photo_path = event.get("photo", "")

                if photo_path:

                    full_path = os.path.join(
                        os.path.dirname(os.path.abspath(__file__)),
                        photo_path
                    )

                    if os.path.isfile(full_path):

                        st.image(
                            full_path,
                            caption=event["name"],
                            width=350
                        )

                    else:
                        st.error("Photo not found: " + full_path)

                else:
                    st.warning("Photo path is empty.")

        else:
            st.info("No festival or event available on this date.")

    else:
        st.info("Please select a date from the calendar.")

    st.markdown("---")

    # FESTIVAL SEARCH

    st.subheader("🔍 Search Festival")

    search_name = st.text_input("Enter Festival Name")

    if search_name:

        search_results = [
            event for event in festivals
            if search_name.lower() in event["name"].lower()
        ]

        if search_results:

            for event in search_results:

                st.write(
                    f"🎉 {event['name']} - "
                    f"{event['date'].strftime('%d-%m-%Y')}"
                )

        else:
            st.warning("No festival found.")


# =====================================
# ANALYTICS
# =====================================

elif page == "Analytics":

    st.header("📈 Festival Analytics")

    df = pd.DataFrame(festivals)

    if not df.empty:

        df["date"] = pd.to_datetime(df["date"])

        st.subheader("📊 Festival Data")

        st.dataframe(
            df,
            use_container_width=True
        )

        st.markdown("---")

        st.subheader("Category-wise Festival Analysis")

        category_count = df["category"].value_counts()

        st.bar_chart(category_count)

        st.markdown("---")

        st.subheader("Month-wise Festival Analysis")

        df["Month"] = df["date"].dt.month_name()

        month_count = df["Month"].value_counts()

        st.bar_chart(month_count)

        st.markdown("---")

        st.subheader("⬇️ Download Festival Data")

        csv_data = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Festival CSV",
            data=csv_data,
            file_name="festival_data.csv",
            mime="text/csv"
        )

    else:
        st.info("No festival data available.")


# =====================================
# TASK PLANNER
# =====================================

elif page == "Task Planner":

    st.header("📝 Personal Task Planner")

    st.subheader("➕ Add New Task")

    with st.form("add_task_form"):

        task_name = st.text_input("Task Name")

        task_date = st.date_input(
            "Select Date",
            value=today
        )

        task_time = st.time_input(
            "Select Time",
            value=time(9, 0)
        )

        priority = st.selectbox(
            "Priority",
            ["Low", "Medium", "High"]
        )

        add_button = st.form_submit_button("Add Task")

        if add_button:

            if task_name.strip():

                db_add_task(
                    task_name,
                    task_date,
                    task_time,
                    priority
                )

                st.success("Task added successfully!")
                st.rerun()

            else:
                st.warning("Please enter task name.")

    st.markdown("---")

    # VIEW TASKS

    tasks = get_tasks()

    st.subheader("📋 Task Details")

    if tasks:

        task_data = []

        for task in tasks:

            task_data.append({
                "ID": task["id"],
                "Task Name": task["name"],
                "Date": task["date"],
                "Time": task["time"],
                "Priority": task["priority"],
                "Status": task["status"]
            })

        task_df = pd.DataFrame(task_data)

        st.dataframe(
            task_df,
            use_container_width=True
        )

        st.markdown("---")

        # EDIT TASK

        st.subheader("✏️ Edit Task")

        task_ids = [task["id"] for task in tasks]

        selected_task_id = st.selectbox(
            "Select Task ID to Edit",
            task_ids
        )

        selected_task = next(
            task for task in tasks
            if task["id"] == selected_task_id
        )

        with st.form("edit_task_form"):

            edit_name = st.text_input(
                "Task Name",
                value=selected_task["name"]
            )

            edit_date = st.date_input(
                "Task Date",
                value=convert_date(selected_task["date"]),
                key="edit_date"
            )

            edit_time = st.time_input(
                "Task Time",
                value=convert_time(selected_task["time"]),
                key="edit_time"
            )

            edit_priority = st.selectbox(
                "Priority",
                ["Low", "Medium", "High"],
                index=["Low", "Medium", "High"].index(
                    selected_task["priority"]
                )
            )

            edit_status = st.selectbox(
                "Status",
                ["Pending", "Completed"],
                index=(
                    0 if selected_task["status"] == "Pending"
                    else 1
                )
            )

            update_button = st.form_submit_button("Update Task")

            if update_button:

                db_update_task(
                    selected_task_id,
                    edit_name,
                    edit_date,
                    edit_time,
                    edit_priority,
                    edit_status
                )

                st.success("Task updated successfully!")
                st.rerun()

        st.markdown("---")

        # DELETE TASK

        st.subheader("🗑️ Delete Task")

        delete_id = st.selectbox(
            "Select Task ID to Delete",
            task_ids,
            key="delete_task_id"
        )

        if st.button("Delete Selected Task"):

            db_delete_task(delete_id)

            st.success("Task deleted successfully!")
            st.rerun()

    else:
        st.info("No tasks available. Add your first task!")

    st.markdown("---")

    # TASK NOTIFICATIONS

    st.subheader("🔔 Task Notifications")

    tasks = get_tasks()

    current_datetime = datetime.now()

    pending_tasks = [
        task for task in tasks
        if task["status"] == "Pending"
    ]

    st.write("Pending Tasks Count:", len(pending_tasks))

    if not pending_tasks:

        st.success("No pending tasks. Great work!")

    else:

        for task in pending_tasks:

            task_datetime = datetime.combine(
                convert_date(task["date"]),
                convert_time(task["time"])
            )

            if task_datetime < current_datetime:

                st.error(
                    f"⏰ Overdue Task: {task['name']}"
                )

            elif task_datetime <= current_datetime + timedelta(hours=1):

                st.warning(
                    f"🔔 Upcoming Task (within 1 hour): {task['name']}"
                )

            elif task_datetime.date() == today:

                st.info(
                    f"📅 Today's Task: {task['name']} "
                    f"at {task['time']}"
                )


# =====================================
# AI SUGGESTIONS
# =====================================

elif page == "AI Suggestions":

    st.header("🤖 Smart AI Suggestions")

    st.write(
        "Smart Calendar AI analyses your tasks "
        "and gives simple productivity suggestions."
    )

    tasks = get_tasks()

    if not tasks:

        st.info("Add some tasks to get suggestions.")

    else:

        pending_tasks = [
            task for task in tasks
            if task["status"] == "Pending"
        ]

        completed_tasks = [
            task for task in tasks
            if task["status"] == "Completed"
        ]

        st.subheader("📊 Your Productivity")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Tasks", len(tasks))
        col2.metric("Pending Tasks", len(pending_tasks))
        col3.metric("Completed Tasks", len(completed_tasks))

        st.markdown("---")

        st.subheader("💡 Smart Suggestions")

        if pending_tasks:

            high_priority = [
                task for task in pending_tasks
                if task["priority"] == "High"
            ]

            if high_priority:

                st.warning(
                    "Complete your high-priority tasks first."
                )

            else:

                st.info(
                    "You have pending tasks. "
                    "Create a daily schedule to complete them."
                )

            overdue_tasks = [
                task for task in pending_tasks
                if datetime.combine(
                    convert_date(task["date"]),
                    convert_time(task["time"])
                ) < datetime.now()
            ]

            if overdue_tasks:

                st.error(
                    f"You have {len(overdue_tasks)} overdue task(s). "
                    "Try completing them first."
                )

            st.write(
                "✅ Divide large tasks into smaller tasks."
            )

            st.write(
                "✅ Give priority to important work."
            )

            st.write(
                "✅ Follow a fixed daily timetable."
            )

        else:

            st.success(
                "Excellent! You have completed all your pending tasks."
            )

        if completed_tasks:

            completion_rate = (
                len(completed_tasks) / len(tasks)
            ) * 100

            st.subheader("📈 Task Completion Rate")

            st.progress(completion_rate / 100)

            st.write(
                f"Completed: {completion_rate:.1f}%"
            )


# =====================================
# FOOTER
# =====================================

st.markdown("---")

st.caption(
    "📅 Smart Calendar AI | Python + Streamlit + SQLite"
)
