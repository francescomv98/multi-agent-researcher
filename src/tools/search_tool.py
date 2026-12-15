import os
from crewai_tools import SerperDevTool
from src.config.settings import get_settings


def get_search_tool() -> SerperDevTool:
    # SerperDevTool reads the key from the environment, while pydantic-settings
    # does not export .env values, so pass it on explicitly
    os.environ["SERPER_API_KEY"] = get_settings().serper_api_key.get_secret_value()
    return SerperDevTool()
