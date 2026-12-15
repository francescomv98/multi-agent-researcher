from pathlib import Path
from typing import Callable, Optional
from src.crew import ResearchCrew
from src.utils.report_writer import ReportWriter, report_path_for, strip_code_fence

MAX_TOPIC_LENGTH = 300


def validate_topic(topic: str) -> str:
    topic = topic.strip()
    if not topic:
        raise ValueError("Research topic cannot be empty")
    if len(topic) > MAX_TOPIC_LENGTH:
        raise ValueError(f"Research topic cannot be longer than {MAX_TOPIC_LENGTH} characters")
    return topic


def run_research(topic: str, on_task_done: Optional[Callable] = None) -> Path:
    topic = validate_topic(topic)

    crew = ResearchCrew().crew()
    if on_task_done:
        crew.task_callback = on_task_done

    result = crew.kickoff(inputs={"topic": topic})

    report = strip_code_fence(result.raw or "")
    if not report:
        raise RuntimeError("The crew finished but returned an empty report")

    path = report_path_for(topic)
    ReportWriter(path).save(report)
    return path
