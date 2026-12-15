import logging
import pytest
import main
from src.config.settings import ConfigError


@pytest.fixture(autouse=True)
def stub_settings(monkeypatch):
    monkeypatch.setattr(main, "get_settings", lambda: None)
    # Keep test runs out of the real logs/app.log
    monkeypatch.setattr(main, "setup_logger", lambda: logging.getLogger("test-main"))


def answer(monkeypatch, value):
    def fake_input(prompt):
        if isinstance(value, BaseException):
            raise value
        return value
    monkeypatch.setattr("builtins.input", fake_input)


def test_success_returns_zero(monkeypatch, tmp_path):
    answer(monkeypatch, "AI agents")
    monkeypatch.setattr(main, "run_research", lambda topic: tmp_path / "r.md")
    assert main.main() == 0


def test_empty_topic_does_not_start_research(monkeypatch):
    answer(monkeypatch, "   ")
    monkeypatch.setattr(main, "run_research", lambda topic: pytest.fail("should not run"))
    assert main.main() == 1


def test_crew_failure_returns_one(monkeypatch):
    answer(monkeypatch, "AI agents")

    def boom(topic):
        raise RuntimeError("API down")
    monkeypatch.setattr(main, "run_research", boom)
    assert main.main() == 1


def test_config_error_returns_one(monkeypatch):
    def bad_settings():
        raise ConfigError("missing keys")
    monkeypatch.setattr(main, "get_settings", bad_settings)
    assert main.main() == 1


@pytest.mark.parametrize("error", [EOFError(), KeyboardInterrupt()])
def test_cancelled_input_returns_130(monkeypatch, error):
    answer(monkeypatch, error)
    assert main.main() == 130
