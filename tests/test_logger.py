import logging
from src.utils.logger import LOGGER_NAME, setup_logger


def test_setup_logger_is_idempotent(tmp_path):
    logger = logging.getLogger(LOGGER_NAME)
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
    root_handlers = list(logging.getLogger().handlers)

    try:
        first = setup_logger(tmp_path)
        second = setup_logger(tmp_path)

        assert first is second
        assert len(first.handlers) == 2
        assert not first.propagate
        assert logging.getLogger().handlers == root_handlers

        first.info("hello")
        for handler in first.handlers:
            handler.flush()
        assert "hello" in (tmp_path / "app.log").read_text(encoding="utf-8")
    finally:
        for handler in list(logger.handlers):
            handler.close()
            logger.removeHandler(handler)
