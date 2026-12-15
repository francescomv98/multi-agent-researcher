import pytest
from pydantic import ValidationError
from src.config import settings as settings_module
from src.config.settings import ConfigError, Settings, get_settings
from src.paths import PROJECT_ROOT

KEYS = ["OPENAI_API_KEY", "SERPER_API_KEY", "MODEL_NAME", "TEMPERATURE", "VERBOSE"]


@pytest.fixture(autouse=True)
def isolated_env(monkeypatch, tmp_path):
    for key in KEYS:
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setitem(Settings.model_config, "env_file", tmp_path / ".env")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_valid_settings():
    s = Settings(openai_api_key="sk-test", serper_api_key="serper-test")
    assert s.openai_api_key.get_secret_value() == "sk-test"
    assert s.model_name == "gpt-4.1-mini"


def test_api_keys_are_not_shown_in_repr():
    s = Settings(openai_api_key="sk-test", serper_api_key="serper-test")
    assert "sk-test" not in repr(s)


@pytest.mark.parametrize("value", ["", "   "])
def test_blank_api_key_is_rejected(value):
    with pytest.raises(ValidationError):
        Settings(openai_api_key=value, serper_api_key="serper-test")


@pytest.mark.parametrize("value", [-0.1, 2.5])
def test_temperature_out_of_range_is_rejected(value):
    with pytest.raises(ValidationError):
        Settings(openai_api_key="sk", serper_api_key="s", temperature=value)


def test_missing_keys_give_a_clear_error():
    with pytest.raises(ConfigError) as exc:
        get_settings()
    message = str(exc.value)
    assert "OPENAI_API_KEY" in message
    assert "SERPER_API_KEY" in message


def test_env_file_is_read_from_project_root():
    assert settings_module.ENV_FILE == PROJECT_ROOT / ".env"
    assert (PROJECT_ROOT / "main.py").exists()
