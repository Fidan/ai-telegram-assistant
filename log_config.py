import logging
from pathlib import Path

# Библиотеки, которые печатают длинные traceback при сетевых ошибках
NOISY_LOGGERS = (
    "telegram",
    "telegram.ext",
    "httpx",
    "httpcore",
    "asyncio",
)


def setup_logging() -> None:
    Path("logs").mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler("logs/app.log", encoding="utf-8"),
        ],
        force=True,
    )

    for name in NOISY_LOGGERS:
        logging.getLogger(name).setLevel(logging.CRITICAL)
