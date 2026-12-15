from functools import lru_cache
from crewai import LLM
from src.config.settings import get_settings


@lru_cache
def get_llm() -> LLM:
    settings = get_settings()
    return LLM(
        model=settings.model_name,
        temperature=settings.temperature,
        api_key=settings.openai_api_key.get_secret_value(),
        timeout=settings.llm_timeout,
        max_retries=settings.llm_max_retries
    )
