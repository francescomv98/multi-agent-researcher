import logging
from pathlib import Path
from src.paths import LOGS_DIR

LOGGER_NAME = "researcher"


def setup_logger(log_dir: Path = LOGS_DIR) -> logging.Logger:
    logger = logging.getLogger(LOGGER_NAME)

    # Streamlit re-runs the script on every interaction: configure only once
    if logger.handlers:
        return logger

    log_dir.mkdir(parents=True, exist_ok=True)
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    for handler in (
        logging.FileHandler(log_dir / "app.log", encoding="utf-8"),
        logging.StreamHandler()
    ):
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    logger.setLevel(logging.INFO)
    # Keep our records out of the root logger, which libraries may configure
    logger.propagate = False
    return logger
