# Morphosis - MEP Clash Detection System

## Project Overview
Morphosis is an automated MEP (Mechanical, Electrical, Plumbing) system layout and clash detection tool designed for Grasshopper/Rhino. The project generates multi-system layouts with intelligent 3D clash detection, priority-based conflict resolution, and automatic bend generation to resolve spatial conflicts between different MEP systems.

**Primary Goal:** Automate the complex task of routing multiple MEP systems through buildings while detecting and resolving spatial conflicts in 3D space.

## Tech Stack & Conventions

### Core Technologies
- **IronPython 2.7** - Python runtime for Grasshopper (legacy Python, not Python 3.x)
- **Rhino 7+ with Grasshopper** - CAD platform and visual programming environment
- **RhinoCommon API** - Python bindings for Rhino geometry operations
- **.NET Framework** - Underlying platform for IronPython integration

### Project Structure
```
├── src/                      # Core Python modules
│   ├── main.py              # Main orchestration module
│   ├── clash_detector.py    # 3D clash detection logic
│   ├── system_item.py       # System component definitions
│   ├── rooms.py             # Room and branch routing logic
│   ├── row_builder.py       # Row layout generation
│   ├── system_definitions.py # System configuration and properties
│   ├── bbox_utils.py        # Bounding box utilities
│   ├── branch_builder.py    # Branch routing logic
│   ├── corridor_path.py     # Corridor path generation
│   ├── geometry_builder.py  # Geometry construction utilities
│   └── dimension_builder.py # Dimension calculation utilities
├── gh_python_dev/           # Grasshopper integration
│   └── gh_loader.py         # Loader script for Grasshopper
└── remote.gh                # Grasshopper definition file
```

### Dependencies
- Rhino.Geometry (rg) - 3D geometry operations
- System.Drawing.Color - Color definitions for MEP systems
- Standard Python libraries (importlib, math, etc.)

## Coding Guidelines

### Python Code Style
- **Naming Conventions:**
  - `snake_case` for variables, functions, and module names
  - `PascalCase` for class names
  - `UPPER_CASE` for constants (e.g., `MEP_SYSTEMS_DATA`)
- **Indentation:** 4 spaces (no tabs)
- **Line Length:** Aim for ~80-100 characters, but can extend for clarity
- **Imports:** Group in order: standard library, third-party (clr, Rhino), local modules

### Documentation Standards
- **Module Docstrings:** Every module should have a docstring explaining its purpose
  ```python
  """
  Brief module description.
  
  More detailed explanation if needed, including key classes/functions.
  """
  ```
- **Class Docstrings:** Describe the class purpose and key responsibilities
- **Function Docstrings:** Include Args, Returns, and behavior notes for complex functions
- **Inline Comments:** Use sparingly, only for non-obvious logic

### Module Import Pattern
The project uses a consistent import pattern with reload support for live development:
```python
try:
    import module_name
    importlib.reload(module_name)
except ImportError:
    module_name = None
```

### Error Handling
- Use try-except blocks for external dependencies and file operations
- Gracefully handle missing modules (return None or default values)
- Log meaningful error messages when failures occur

## Key Architectural Patterns

### 1. MEP System Configuration
Systems are defined in `system_definitions.py` with properties:
- `radius` - Pipe physical radius
- `clearance_left/right` - Required spacing from other systems
- `color` - Visual representation color
- `priority` - Conflict resolution priority (lower = higher priority)

### 2. Clash Detection Pipeline
The clash detection follows this flow:
1. **Geometry Creation** - Build 3D polylines for each MEP system
2. **Segment Registration** - Create `PipeSegment` objects with metadata
3. **Clash Detection** - Check for 3D geometric intersections between segments
4. **Clash Resolution** - Generate bends based on priority and clearances
5. **Final Assembly** - Combine resolved geometry

### 3. Room-Based Routing
- Rooms define spatial boundaries for MEP routing
- Branch routing uses room connections to find paths
- Corridor paths serve as backbone for system distribution

### 4. Priority-Based Resolution
- Systems with lower priority values take precedence
- Gas systems have safety-based priority
- Larger pipes (vents) typically have higher priority

### 5. Geometry Building
- Uses RhinoCommon's `Rhino.Geometry` namespace
- Primary types: `Point3d`, `Polyline`, `Line`, `Curve`
- Bounding box utilities for spatial queries

## Development Workflow

### Local Development
1. Update path in `gh_python_dev/gh_loader.py` to match local directory
2. Open `remote.gh` in Grasshopper
3. Modifications to Python modules auto-reload via `importlib.reload()`
4. Run Python component in Grasshopper to execute

### Adding New MEP Systems
1. Add system definition to `MEP_SYSTEMS_DATA` in `system_definitions.py`
2. Include: radius, clearances, color, and priority
3. System will automatically be included in clash detection

### Testing Approach
- Primary testing happens through Grasshopper visual validation
- Verify clash detection visually in 3D viewport
- Check that bends resolve conflicts appropriately
- Validate system priorities are respected

## Common Patterns & Anti-Patterns

### ✅ DO
- Use `Rhino.Geometry` types for all spatial operations
- Reload modules for development iteration
- Follow priority-based conflict resolution
- Document complex geometric calculations
- Use descriptive variable names for clarity

### ❌ DON'T
- Avoid mixing coordinate systems without documentation
- Don't hard-code system properties outside `system_definitions.py`
- Avoid modifying geometry in-place without tracking changes
- Don't skip reload logic in development modules
- Avoid tightly coupling modules (maintain separation of concerns)

## Resources & References

- **Rhino Developer Docs:** https://developer.rhino3d.com/
- **RhinoCommon API:** https://developer.rhino3d.com/api/RhinoCommon/
- **Grasshopper API:** https://developer.rhino3d.com/guides/rhinopython/
- **Project README:** [README.md](../README.md)

## Special Considerations

### IronPython Limitations
- IronPython 2.7 (legacy Python) used by Grasshopper
- No support for modern Python 3 features:
  - No f-strings (use `.format()` or `%` formatting)
  - No type hints (Python 3.5+)
  - No async/await syntax
  - Limited support for newer standard library modules
- Standard library may have differences from CPython
- String formatting should use `.format()` or `%` style, not f-strings

### Geometry Precision
- Work with appropriate tolerances for 3D operations
- Be mindful of floating-point precision in clash detection
- Use proper distance calculations for 3D space

### Performance
- Clash detection can be computationally intensive
- Consider optimization for large numbers of systems
- Spatial indexing (bounding boxes) helps reduce comparisons

## Future Development
- Enhanced visualization of clash zones
- Support for more complex pipe routing patterns
- Integration with BIM file formats
- Automated report generation for detected clashes
