import streamlit as st
from src.config.settings import ConfigError, get_settings
from src.paths import REPORTS_DIR
from src.research import MAX_TOPIC_LENGTH, run_research
from src.utils.logger import setup_logger

STEPS = ["Planning", "Researching", "Writing the report", "Reviewing"]

logger = setup_logger()

st.set_page_config(page_title="Multi-Agent Researcher", page_icon="🔎", layout="wide")

try:
    get_settings()
except ConfigError as e:
    st.error(f"Configuration error: {e}")
    st.stop()


def list_reports():
    if not REPORTS_DIR.exists():
        return []
    return sorted(REPORTS_DIR.glob("*.md"), reverse=True)


def show_report(path):
    content = path.read_text(encoding="utf-8")
    st.download_button(
        "Download .md",
        data=content,
        file_name=path.name,
        mime="text/markdown"
    )
    st.markdown(content)


# After a new run, clear the sidebar selection so any past report can be opened again
if st.session_state.pop("clear_selection", False):
    st.session_state.pop("selected_report", None)

if st.session_state.pop("report_ready", False):
    st.toast("Report ready", icon="✅")

with st.sidebar:
    st.header("Past reports")
    reports = list_reports()
    if reports:
        def open_selected():
            st.session_state.report_path = st.session_state.selected_report

        st.radio(
            "Open a report",
            reports,
            index=None,
            key="selected_report",
            format_func=lambda p: p.stem,
            label_visibility="collapsed",
            on_change=open_selected
        )
    else:
        st.caption("No reports yet.")

st.title("Multi-Agent Researcher")
st.caption("Planner → Researcher → Writer → Reviewer")

with st.form("research"):
    topic = st.text_input(
        "Research topic",
        placeholder="e.g. Renewable energy in Italy",
        max_chars=MAX_TOPIC_LENGTH
    )
    submitted = st.form_submit_button("Start research", type="primary")

if submitted:
    if not topic.strip():
        st.warning("Please enter a topic first.")
    else:
        logger.info(f"Starting research for topic: {topic.strip()}")
        with st.status(f"{STEPS[0]}...", expanded=True) as status:
            progress = {"done": 0}

            def on_task_done(output):
                step = progress["done"]
                progress["done"] = step + 1
                if step < len(STEPS):
                    st.write(f"✅ {STEPS[step]}")
                if step + 1 < len(STEPS):
                    status.update(label=f"{STEPS[step + 1]}...")

            try:
                path = run_research(topic, on_task_done=on_task_done)
            except Exception as e:
                logger.exception("Crew execution failed")
                status.update(label="Something went wrong", state="error")
                st.error(str(e))
            else:
                logger.info(f"Report saved to {path}")
                st.session_state.report_path = path
                st.session_state.clear_selection = True
                st.session_state.report_ready = True
                # Rerun so the sidebar lists the new report
                st.rerun()

report_path = st.session_state.get("report_path")
if report_path and report_path.exists():
    st.divider()
    show_report(report_path)
