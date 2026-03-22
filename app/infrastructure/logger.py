import logging
import sys
import os
from datetime import date
from logging.handlers import TimedRotatingFileHandler


def setup_logger():
    logger = logging.getLogger("rest_api")
    logger.setLevel(logging.DEBUG)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%d-%m-%Y %H:%M:%S"
    )

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)

    if not os.getenv("TESTING"):
        os.makedirs("logs", exist_ok=True)

        file_handler = TimedRotatingFileHandler(
            f"logs/{date.today().strftime('%d-%m-%Y')}_rest_api.log",
            when="midnight",
            interval=1,
            encoding="utf-8"
        )
        file_handler.suffix = "%d-%m-%Y"
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    if not logger.handlers:
        logger.addHandler(console_handler)

    return logger


logger = setup_logger()
