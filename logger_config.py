import logging
import os
from logging.handlers import RotatingFileHandler


def setup_logger(name: str, log_file_path: str, level: str = "INFO", propagate: bool = False) -> logging.Logger:
    """Configure named logger with console and rotating file handlers."""
    numeric_level = getattr(logging, level.upper(), logging.INFO)

    # Ensure directory exists
    log_dir = os.path.dirname(os.path.abspath(log_file_path))
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)

    # Common formatter
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)

    # Rotating file handler (5 files x 5MB)
    file_handler = RotatingFileHandler(
        filename=log_file_path,
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setLevel(numeric_level)
    file_handler.setFormatter(formatter)

    # Get or create the named logger
    logger = logging.getLogger(name)
    logger.setLevel(numeric_level)
    logger.propagate = propagate  # Prevent messages from propagating to root logger

    # Avoid duplicate handlers if reconfigured
    _clear_handlers(logger)
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger


def _clear_handlers(logger: logging.Logger) -> None:
    """Remove all handlers from logger."""
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)


# def setup_logging(log_file_path: str, level: str = "INFO") -> None:
#     """Configure root logger with console and rotating file handlers.
#
#     Creates parent directory for the log file if it doesn't exist.
#     """
#     numeric_level = getattr(logging, level.upper(), logging.INFO)
#
#     # Ensure directory exists
#     log_dir = os.path.dirname(os.path.abspath(log_file_path))
#     if log_dir and not os.path.exists(log_dir):
#         os.makedirs(log_dir, exist_ok=True)
#
#     # Common formatter
#     formatter = logging.Formatter(
#         fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
#         datefmt="%Y-%m-%d %H:%M:%S",
#     )
#
#     # Console handler
#     console_handler = logging.StreamHandler()
#     console_handler.setLevel(numeric_level)
#     console_handler.setFormatter(formatter)
#
#     # Rotating file handler (5 files x 5MB)
#     file_handler = RotatingFileHandler(
#         filename=log_file_path,
#         maxBytes=5 * 1024 * 1024,
#         backupCount=5,
#         encoding="utf-8",
#     )
#     file_handler.setLevel(numeric_level)
#     file_handler.setFormatter(formatter)
#
#     root_logger = logging.getLogger()
#     root_logger.setLevel(numeric_level)
#
#     # Avoid duplicate handlers if reconfigured
#     _clear_handlers(root_logger)
#     root_logger.addHandler(console_handler)
#     root_logger.addHandler(file_handler)
#
#
# def _clear_handlers(logger: logging.Logger) -> None:
#     for h in list(logger.handlers):
#         logger.removeHandler(h)
#         try:
#             h.close()
#         except Exception:
#             pass


