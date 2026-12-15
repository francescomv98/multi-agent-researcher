from types import SimpleNamespace
import pytest
from src import research


class FakeCrew:
    def __init__(self, raw):
        self.raw = raw
        self.task_callback = None
        self.inputs = None

    def kickoff(self, inputs):
        self.inputs = inputs
        return SimpleNamespace(raw=self.raw)


@pytest.fixture
def fake_crew(monkeypatch, tmp_path):
    def install(raw):
        crew = FakeCrew(raw)
        monkeypatch.setattr(research, "ResearchCrew", lambda: SimpleNamespace(crew=lambda: crew))
        monkeypatch.setattr(
            research, "report_path_for",
            lambda topic: tmp_path / f"{topic}.md"
        )
        return crew
    return install


@pytest.mark.parametrize("topic", ["", "   ", "x" * (research.MAX_TOPIC_LENGTH + 1)])
def test_invalid_topic_is_rejected(topic):
    with pytest.raises(ValueError):
        research.validate_topic(topic)


def test_run_research_saves_report_without_fence(fake_crew):
    crew = fake_crew("```markdown\n# Report\n```")
    callback = lambda output: None

    path = research.run_research("  AI  ", on_task_done=callback)

    assert crew.inputs == {"topic": "AI"}
    assert crew.task_callback is callback
    assert path.read_text(encoding="utf-8") == "# Report"


@pytest.mark.parametrize("raw", [None, "", "  ", "```markdown\n```"])
def test_empty_report_raises(fake_crew, raw):
    fake_crew(raw)
    with pytest.raises(RuntimeError):
        research.run_research("AI")
