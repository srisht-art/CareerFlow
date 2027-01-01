"""Home page: key numbers and charts."""
from datetime import date

import plotly.express as px
import streamlit as st

from src.database.connection import session_scope
from src.database.setup import DEFAULT_USER_ID as USER
from src.services.analytics_service import summarize
from src.services.reminder_service import group_open_reminders


def render(engine) -> None:
    st.title("Dashboard")
    with session_scope(engine) as session:
        summary = summarize(session, USER)
        overdue = len(group_open_reminders(session, USER, date.today())["Overdue"])

    if summary.total == 0:
        st.info("No applications yet. Add one on the Applications page.")
        return

    if overdue:
        st.warning(f"{overdue} overdue reminder(s). Check the Reminders page.")

    columns = st.columns(4)
    columns[0].metric("Total", summary.total)
    columns[1].metric("Submitted", summary.submitted)
    columns[2].metric("Response rate", f"{summary.response_rate}%")
    columns[3].metric("Interview rate", f"{summary.interview_rate}%")

    st.subheader("Applications by status")
    st.plotly_chart(px.bar(
        x=list(summary.by_status), y=list(summary.by_status.values()),
        labels={"x": "Status", "y": "Applications"},
    ))

    st.subheader("Applications per week")
    if summary.by_week:
        figure = px.bar(
            x=[f"{week:%d %b %Y}" for week in summary.by_week],
            y=list(summary.by_week.values()),
            labels={"x": "Week starting", "y": "Applications"},
        )
        figure.update_xaxes(type="category")
        st.plotly_chart(figure)
    else:
        st.info("Add applied dates to see the timeline.")
    if summary.missing_date:
        st.caption(f"{summary.missing_date} submitted application(s) have no applied date.")
