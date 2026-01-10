"""
Shared logging configuration for supermarket microservices.

Provides centralized logging setup with consistent formatting across all services.
Supports structured logging with context information like request IDs and service names.
"""
import logging
import sys
from typing import Optional
from datetime import datetime


class ServiceFormatter(logging.Formatter):
    """
    Custom formatter that includes service name and structured output.
    """

    def __init__(self, service_name: str, fmt: Optional[str] = None):
        self.service_name = service_name
        if fmt is None:
            fmt = (
                "%(asctime)s | %(levelname)-8s | %(service_name)s | "
                "%(name)s:%(lineno)d | %(message)s"
            )
        super().__init__(fmt, datefmt="%Y-%m-%d %H:%M:%S")

    def format(self, record: logging.LogRecord) -> str:
        record.service_name = self.service_name
        return super().format(record)


def setup_logging(
    service_name: str,
    level: int = logging.INFO,
    log_to_file: bool = False,
    log_file_path: Optional[str] = None,
) -> logging.Logger:
    """
    Setup logging configuration for a service.

    Parameters
    ----------
    service_name : str
        Name of the service (e.g., 'cash-register-service', 'analytics-service')
    level : int, default=logging.INFO
        Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    log_to_file : bool, default=False
        Whether to also log to a file
    log_file_path : str, optional
        Path to log file. If None and log_to_file is True, uses default path.

    Returns
    -------
    logging.Logger
        Configured logger for the service
    """
    # Get or create root logger for the service
    logger = logging.getLogger(service_name)
    logger.setLevel(level)

    # Remove existing handlers to avoid duplicates
    logger.handlers = []

    # Create formatter
    formatter = ServiceFormatter(service_name)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler (optional)
    if log_to_file:
        if log_file_path is None:
            log_file_path = f"/var/log/{service_name}.log"
        try:
            file_handler = logging.FileHandler(log_file_path)
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except (PermissionError, FileNotFoundError):
            logger.warning(f"Could not create log file at {log_file_path}")

    # Prevent propagation to root logger
    logger.propagate = False

    return logger


def get_logger(name: str, service_name: Optional[str] = None) -> logging.Logger:
    """
    Get a logger with the given name under the service namespace.

    Parameters
    ----------
    name : str
        Logger name (typically module name like 'api.purchases')
    service_name : str, optional
        Parent service name. If None, returns a standalone logger.

    Returns
    -------
    logging.Logger
        Logger instance
    """
    if service_name:
        return logging.getLogger(f"{service_name}.{name}")
    return logging.getLogger(name)


class RequestLogger:
    """
    Context manager for logging request lifecycle.

    Examples
    --------
    >>> with RequestLogger(logger, "GET /api/products") as req_log:
    ...     products = fetch_products()
    ...     req_log.log_info(f"Found {len(products)} products")
    """

    def __init__(self, logger: logging.Logger, operation: str):
        self.logger = logger
        self.operation = operation
        self.start_time = None

    def __enter__(self):
        self.start_time = datetime.now()
        self.logger.info(f"Started: {self.operation}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = (datetime.now() - self.start_time).total_seconds() * 1000
        if exc_type:
            self.logger.error(
                f"Failed: {self.operation} | Duration: {duration:.2f}ms | "
                f"Error: {exc_type.__name__}: {exc_val}"
            )
        else:
            self.logger.info(f"Completed: {self.operation} | Duration: {duration:.2f}ms")
        return False  # Don't suppress exceptions

    def log_info(self, message: str):
        """Log info message within request context."""
        self.logger.info(f"{self.operation} | {message}")

    def log_warning(self, message: str):
        """Log warning message within request context."""
        self.logger.warning(f"{self.operation} | {message}")

    def log_error(self, message: str):
        """Log error message within request context."""
        self.logger.error(f"{self.operation} | {message}")

    def log_debug(self, message: str):
        """Log debug message within request context."""
        self.logger.debug(f"{self.operation} | {message}")

