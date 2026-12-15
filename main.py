import sys
from src.config.settings import ConfigError, get_settings
from src.research import run_research, validate_topic
from src.utils.logger import setup_logger


def main() -> int:
    logger = setup_logger()

    try:
        get_settings()

        topic = validate_topic(input("Research topic: "))
        logger.info(f"Starting research for topic: {topic}")

        report_path = run_research(topic)

        logger.info(f"Report saved to {report_path}")
        return 0

    except (EOFError, KeyboardInterrupt):
        logger.info("Research cancelled")
        return 130
    except ConfigError as e:
        logger.error(f"Configuration error: {e}")
    except ValueError as e:
        logger.error(f"Validation error: {e}")
    except Exception:
        logger.exception("Crew execution failed")
    return 1


if __name__ == "__main__":
    sys.exit(main())
