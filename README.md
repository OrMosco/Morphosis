# Dalus - MEP Clash Detection System

Automated MEP (Mechanical, Electrical, Plumbing) system layout and clash detection for Grasshopper/Rhino.

## Features
- Multi-system layout generation with configurable parameters
- 3D clash detection with priority-based resolution
- Automatic bend generation to resolve conflicts
- Room-based branch routing with intelligent path finding

## Project Structure
- `src/` - Core Python modules
  - `main.py` - Main entry point
  - `clash_detector.py` - 3D clash detection logic
  - `system_item.py` - System component definitions
  - `rooms.py` - Room and branch routing logic
  - `row_builder.py` - Row layout generation
  - `system_definitions.py` - System configuration
  - `bbox_utils.py` - Bounding box utilities
  - `logging_config.py` - Centralized logging configuration
- `gh_python_dev/` - Grasshopper integration
  - `gh_loader.py` - Loader script for Grasshopper
- `remote.gh` - Grasshopper definition file

## Setup
1. Clone the repository
2. Update the path in `gh_python_dev/gh_loader.py` to match your local directory
3. Open `remote.gh` in Grasshopper
4. Run the Python component to execute the clash detection

## Logging

The project uses Python's built-in `logging` module for debug and status output. 

### Quick Start

By default, Python will output WARNING and ERROR level messages. To enable info or debug output, configure logging at the start of your script:

```python
import logging
import logging_config

# Enable standard output (recommended)
logging_config.configure_logging(level=logging.INFO)

# Or use convenience functions
logging_config.set_debug_mode()   # Enable verbose debug output
logging_config.set_quiet_mode()   # Show only warnings and errors
```

### Logging Levels

- `logging.DEBUG` - Verbose output including all geometry details and calculations
- `logging.INFO` - Standard output with progress and summary information (recommended)
- `logging.WARNING` - Only warnings and errors
- `logging.ERROR` - Only errors

## Requirements
- Python 3.x
- Rhino 7+ with Grasshopper
- Required Python packages: (add as needed)
