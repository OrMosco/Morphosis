"""
Logging configuration for the Morphosis MEP system.

This module provides centralized logging configuration. Import and call
configure_logging() at the start of your application to set up logging.
"""

import logging
import sys


def configure_logging(level=logging.INFO, format_string=None):
    """
    Configure logging for the entire application.
    
    Args:
        level: Logging level (logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR)
        format_string: Optional custom format string for log messages
    
    Example:
        import logging_config
        logging_config.configure_logging(level=logging.DEBUG)
    """
    if format_string is None:
        format_string = '[%(levelname)s] %(name)s: %(message)s'
    
    # Configure root logger
    logging.basicConfig(
        level=level,
        format=format_string,
        stream=sys.stdout,
        force=True  # Override any existing configuration
    )
    
    # Set level for all loggers in this package
    for logger_name in ['clash_detector', 'main', 'branch_builder', 
                        'extract_rooms_by_floor', 'room_manager', 'rooms',
                        'routing_rules', 'systems_json']:
        logging.getLogger(logger_name).setLevel(level)


def set_debug_mode():
    """Enable debug mode with verbose output."""
    configure_logging(level=logging.DEBUG)


def set_quiet_mode():
    """Enable quiet mode with minimal output."""
    configure_logging(level=logging.WARNING)


# Default configuration - users can change this
DEFAULT_LEVEL = logging.INFO

# Auto-configure with default level
configure_logging(level=DEFAULT_LEVEL)
