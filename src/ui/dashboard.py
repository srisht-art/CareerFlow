"""Home page: where every application stands, and key numbers."""
from datetime import date

import plotly.express as px
import streamlit as st

from src.database.connection import session_scope
from src.database.setup import DEFAULT_USER_ID as USER
from src.services.analytics_service import summarize
from src.services.reminder_service import group_open_reminders

STAGES = ("Saved", "Applied", "Screening", "Interview", "Offer")

# Only fixed words and counts go into this HTML, never text typed by a user.
PIPELINE_CSS = """<style>
.pipe{display:flex;flex-wrap:wrap;background:#fff;border:1px solid #DDE2E8;border-radius:12px;overflow:hidden}
.stage{flex:1 1 110px;padding:18px 20px;border-top:4px solid #DDE2E8}
.stage.on{border-top-color:#1F6F5C}
.stage b{display:block;font:600 2.2rem 'Newsreader',serif;color:#1E2A38}
.stage span{color:#5B6877}
</style>"""


def _pipeline(counts: dict[str, int]) -> str:
    cells = "".join(
        f'<div class="stage {"on" if counts[s] else ""}"><b>{counts[s]}</b><span>{s}</span></div>'
        for s in STAGES
    )
    return f'{PIPELINE_CSS}<div class="pipe">{cells}</div>'


def render(engine) -> None:
    st.title("Your job search")
    with session_scope(engine) as session:
        summary = summarize(session, USER)
        overdue = len(group_open_reminders(session, USER, date.today())["Overdue"])

    if summary.total == 0:
        st.info("No applications yet. Add one on the Applications page.")
        return

    if overdue:
        st.warning(f"{overdue} overdue reminder(s). Check the Reminders page.")

    st.html(_pipeline(summary.by_status))
    closed = summary.by_status["Rejected"], summary.by_status["Withdrawn"]
    st.caption(f"Closed: {closed[0]} rejected, {closed[1]} withdrawn.")

    columns = st.columns(4)
    columns[0].metric("Total", summary.total, border=True)
    columns[1].metric("Submitted", summary.submitted, border=True)
    columns[2].metric("Response rate", f"{summary.response_rate}%", border=True)
    columns[3].metric("Interview rate", f"{summary.interview_rate}%", border=True)

    st.subheader("Applications per week")
    if summary.by_week:
        figure = px.bar(
            x=[f"{week:%d %b}" for week in summary.by_week],
            y=list(summary.by_week.values()),
            labels={"x": "Week starting", "y": "Applications"},
        )
        figure.update_traces(marker_color="#1F6F5C")
        figure.update_xaxes(type="category")
        figure.update_yaxes(dtick=1 if max(summary.by_week.values()) < 10 else None)
        figure.update_layout(height=300, bargap=0.45, margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(figure)
    else:
        st.info("Add applied dates to see the timeline.")
    if summary.missing_date:
        st.caption(f"{summary.missing_date} submitted application(s) have no applied date.")
