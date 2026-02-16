"""
Logging configuration for the Morphosis MEP system.

This module provides centralized logging configuration. Import and call
configure_logging() at the start of your application to set up logging.

Note: This module does NOT auto-configure at import. You must explicitly
call configure_logging() to initialize the logging system.
"""

import logging
import sys


def configure_logging(level=logging.INFO, format_string=None):
    """
    Configure logging for the entire application.
    
    Warning: This function will reset any existing logging configuration.
    If you have previously configured logging handlers or formatters,
    they will be replaced by this configuration.
    
    Args:
        level: Logging level (logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR)
        format_string: Optional custom format string for log messages
    
    Example:
        import logging
        import logging_config
        
        # Configure with INFO level (default)
        logging_config.configure_logging(level=logging.INFO)
        
        # Configure with custom format
        logging_config.configure_logging(
            level=logging.DEBUG,
            format_string='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    """
    if format_string is None:
        format_string = '[%(levelname)s] %(name)s: %(message)s'
    
    # Configure root logger
    # Note: force=True will reset any existing logging configuration
    logging.basicConfig(
        level=level,
        format=format_string,
        stream=sys.stdout,
        force=True  # Override any existing configuration
    )
    
    # Configure loggers for this package
    # Note: Python's logging will automatically create these loggers when modules
    # call logging.getLogger(__name__). We set the level here to ensure consistency.
    package_name = __name__.rsplit('.', 1)[0] if '.' in __name__ else ''
    if package_name:
        logging.getLogger(package_name).setLevel(level)
    else:
        # When run as a script, configure common module loggers
        # If you add new modules, their loggers will inherit from the root logger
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


# Default logging level - can be changed by users
DEFAULT_LEVEL = logging.INFO
