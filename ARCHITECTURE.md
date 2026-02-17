# Morphosis - MEP System Architecture Documentation

## Project Overview

**Morphosis** (also known as "Dalus") is an automated MEP (Mechanical, Electrical, Plumbing) system layout and clash detection tool for Grasshopper/Rhino. The system enables architects and engineers to automatically generate, route, and validate MEP system layouts with intelligent clash resolution.

### Key Capabilities
- **Automated Layout Generation**: Creates organized rows of MEP systems (pipes, ducts, cable trays)
- **3D Clash Detection**: Identifies physical conflicts between systems in 3D space
- **Intelligent Bend Resolution**: Automatically applies bends to resolve clashes based on priority
- **Room-Based Routing**: Generates branch connections from main lines to individual rooms
- **Revit Integration**: Imports room data from Revit (JSON) and exports MEP geometry back to Revit
- **Polygon Centerline Extraction**: Uses skeletonization algorithms for optimal routing paths

---

## System Architecture

### High-Level Workflow

```
┌─────────────────┐
│  Revit Building │
│   Model (BIM)   │
└────────┬────────┘
         │
         │ Export Rooms → JSON
         ▼
┌─────────────────────────────────────────┐
│     Morphosis (Grasshopper/Rhino)       │
│                                         │
│  1. Load Room Data (rooms.py)          │
│  2. Define MEP Systems (system_defs)   │
│  3. Generate Layout (geometry_builder) │
│  4. Create Corridor Paths (corridor)   │
│  5. Detect Clashes (clash_detector)    │
│  6. Apply Bends (clash_detector)       │
│  7. Create Branches (branch_builder)   │
│  8. Export to JSON (systems_json)      │
└────────┬────────────────────────────────┘
         │
         │ Export Geometry → JSON
         ▼
┌─────────────────┐
│  Revit Import   │
│  MEP Systems    │
└─────────────────┘
```

### Component Architecture

The system is organized into specialized modules, each handling a specific aspect of MEP generation:

```
src/
├── main.py                    # Orchestration & execution flow
├── system_definitions.py      # MEP system parameters (size, priority, color)
├── rooms.py                   # Room data loading from JSON
├── geometry_builder.py        # Rectangle/circle generation
├── corridor_path.py           # Centerline path generation
├── polygon_centerline.py      # Skeletonization algorithm
├── clash_detector.py          # 3D clash detection & bend resolution
├── branch_builder.py          # Room connections
├── systems_json.py            # Export to JSON for Revit
├── routing_rules.py           # Intelligent routing logic
└── [other utilities]
```

---

## Data Flow

### 1. Input: Room Data from Revit

**Format**: JSON file containing room information
**Location**: `data/rooms_data_floor.json` or `data/rooms_data.json`

**Structure**:
```json
{
  "room_id": "L04.APT.104.A",
  "name": "Kitchen 959",
  "systems": [
    {
      "type": "Drainage",
      "point": [-6.72, 27.10, 0.0]
    },
    {
      "type": "Water",
      "point": [-7.92, 27.70, 0.0]
    }
  ]
}
```

**Key Information**:
- Room identifier and name
- MEP system types needed in each room
- 3D coordinates where each system should connect

### 2. Processing: MEP System Generation

#### A. System Definition
Each MEP system is defined with:
- **Radius**: Pipe/duct diameter
- **Clearance**: Space needed around the system
- **Priority**: Used for clash resolution (lower = higher priority)
- **Color**: Visual representation
- **Type**: Pipe, Duct, Tray, etc.

Example systems:
- Vent Bath: Large ducts (radius=11cm, priority=10)
- Drainage: Medium pipes (radius=4cm, priority=40)
- Electrical: Cable trays (radius=3cm, priority=70)
- Water: Small pipes (radius=4cm, priority=50)

#### B. Layout Generation
1. **Row Creation**: Systems arranged in horizontal rows
2. **Corridor Paths**: Main lines follow building corridors using centerline algorithm
3. **Z-Level Assignment**: Systems positioned at appropriate heights to avoid conflicts
4. **Row 2 (Optional)**: Overflow systems placed in second row with vertical offset

#### C. Clash Detection
The clash detector (`clash_detector.py`) performs sophisticated 3D collision detection:

1. **Segment Conversion**: Converts polylines to pipe segments with radius
2. **Pairwise Testing**: Tests every segment against every other segment
3. **Distance Calculation**: Computes closest points between 3D line segments
4. **Overlap Detection**: Identifies when distance < (radius_a + radius_b)
5. **Clustering**: Groups nearby clashes on the same pipe
6. **Priority Resolution**: Lower priority systems bend around higher priority ones
7. **Bend Application**: Applies vertical bends to resolve conflicts

#### D. Branch Generation
Creates connections from main lines to rooms:
1. **System Matching**: Finds which system serves which room
2. **Closest Point**: Identifies nearest point on main line
3. **Orthogonal Routing**: Creates L-shaped or T-shaped connections
4. **Multi-Level**: Handles vertical drops for systems at different heights
5. **Tree Structure**: Branches can connect to other branches

### 3. Output: Geometry Export

**Format**: JSON file with complete MEP geometry
**Location**: `data/systems_output.json`

**Structure**:
```json
{
  "Drainage": {
    "metadata": {
      "radius": 4.0,
      "priority": 40,
      "shape": "Pipe",
      "dimension": {"radius_cm": 5.5}
    },
    "main_line": {
      "geometry": [[x1,y1,z1], [x2,y2,z2], ...],
      "length": 125.5,
      "bends": 3
    },
    "branches": [
      {
        "geometry": [[x1,y1,z1], [x2,y2,z2], ...],
        "length": 12.3,
        "bends": 1
      }
    ]
  }
}
```

**Contents**:
- Complete 3D geometry as point sequences
- Metadata for each system (size, shape, dimensions)
- Statistics (length, bend count)
- Organized by system type

---

## Core Algorithms

### 1. Polygon Centerline Extraction

**Purpose**: Find optimal routing paths through corridors and irregular spaces

**Algorithm**: Morphological Skeletonization
- Converts polygon to binary image
- Applies thinning algorithm to extract medial axis
- Returns ordered sequence of centerline points

**Use Cases**:
- Corridor routing for main MEP lines
- Path planning through complex spaces
- Maintaining maximum clearance from walls

**Implementation**: `src/polygon_centerline.py`

**Key Function**:
```python
centerline = polygon_centerline(polygon_points, resolution=100)
# Returns: [(x1,y1), (x2,y2), ...]
```

### 2. 3D Clash Detection

**Purpose**: Identify physical conflicts between pipe/duct segments

**Algorithm**: Segment-to-Segment Distance Testing

**Process**:
1. **Representation**: Each pipe/duct is a 3D polyline with radius
2. **Sampling**: Creates sample points along each segment
3. **Distance Test**: For each pair, finds minimum 3D distance
4. **Volumetric Check**: Clash if distance < (radius_A + radius_B)
5. **Overlap Calculation**: Measures penetration depth
6. **Clustering**: Groups nearby clashes on same pipe

**Implementation**: `src/clash_detector.py`

**Key Classes**:
- `PipeSegment`: Represents a pipe section
- `ClashRecord`: Individual clash data
- `ClashCluster`: Group of related clashes

### 3. Priority-Based Bend Resolution

**Purpose**: Resolve clashes by bending lower-priority systems

**Strategy**:
1. **Priority Comparison**: System with higher priority (lower number) stays straight
2. **Bend Direction**: Lower priority system bends vertically (usually downward)
3. **Bend Magnitude**: Based on overlap depth + safety margin
4. **Pipe Surface Generation**: Creates 3D pipe surface with smooth bends

**Parameters**:
- `cluster_distance`: How close clashes must be to group together
- `overlap_threshold`: Minimum overlap to trigger bend
- `safety_margin`: Extra clearance beyond minimum
- `sample_distance`: Spacing between sample points

### 4. Branch Routing

**Purpose**: Connect rooms to main MEP lines

**Strategy**:
1. **Tree Structure**: Branches can connect to main line or other branches
2. **Closest Connection**: Always connects to nearest point
3. **Orthogonal Routing**: Uses L-shapes and T-shapes for clean geometry
4. **Multi-Level**: Handles vertical drops for systems at different heights

**Implementation**: `src/branch_builder.py`

---

## Key Modules Deep Dive

### main.py - Orchestration

The main execution module coordinates all components:

**Functions**:
- `run()`: Main entry point, orchestrates entire workflow
- `_load_systems()`: Creates SystemItem objects from definitions
- `_load_rooms()`: Loads room data from JSON
- `_create_corridor_paths()`: Generates main line geometry
- `_run_clash_detection()`: Executes clash detection and resolution

**Execution Flow**:
1. Load system definitions
2. Load room data
3. Configure rows (which systems go in row 1 vs row 2)
4. Create geometry for row 1
5. Generate corridor paths
6. Create geometry for row 2 (if needed)
7. Create branch connections
8. Run clash detection and apply bends
9. Export to JSON
10. Return all geometry to Grasshopper

### clash_detector.py - Collision Detection

**Size**: ~1463 lines (largest module)

**Key Components**:
- `PipeSegment`: Internal representation of pipe sections
- `ClashRecord`: Stores individual clash data
- `ClashCluster`: Groups related clashes
- `detect_clashes()`: Main detection function
- `apply_bends()`: Applies vertical bends to resolve clashes
- `generate_pipe_surface()`: Creates 3D pipe geometry with bends

**Algorithm Highlights**:
- Uses parametric curve representation for precise calculations
- Implements clustering to avoid over-bending
- Generates smooth pipe surfaces using NURBS curves
- Provides extensive debug output for visualization

### polygon_centerline.py - Path Optimization

**Size**: ~449 lines

**Dependencies**:
- `numpy`: Numerical operations
- `scikit-image`: Skeletonization algorithm
- `scipy`: Scientific computing
- `matplotlib`: Polygon rasterization

**Key Functions**:
- `polygon_centerline()`: Main centerline extraction
- `polygon_centerline_from_curve()`: Rhino curve integration
- `centerline_to_curve()`: Convert back to Rhino curve

**Performance**:
- Resolution 100: ~0.1-0.3 seconds (typical)
- Resolution 200: ~0.3-1.0 seconds (high detail)

### rooms.py - Room Data Management

**Size**: ~417 lines

**Responsibilities**:
- Load room data from JSON files
- Group systems by MEP type
- Convert to Rhino Point3d objects
- Provide room metadata

**Data Structure**:
```python
# Input: Room-centric view
rooms_data = [
  {
    "room_id": "...",
    "name": "...",
    "systems": [...]
  }
]

# Output: System-centric view
room_centers = [
  [point1, point2, ...],  # All points for system type 1
  [point1, point2, ...],  # All points for system type 2
]
```

### systems_json.py - Export Module

**Size**: ~339 lines

**Responsibilities**:
- Serialize Rhino geometry to JSON
- Calculate bend counts and lengths
- Include shape and dimension metadata
- Generate export statistics

**Output Format**: Organized by system type with complete geometry and metadata

### branch_builder.py - Room Connections

**Size**: ~137 lines

**Strategy**:
- Finds closest connection point (main or existing branch)
- Creates orthogonal routing (L-shapes, T-shapes)
- Handles multi-level connections with vertical drops
- Builds tree structure for efficient routing

---

## Visual Debugging

### Pipe Bend Visualization

The system generates visual debugging geometry to help understand clash resolution:

#### 1. Pipe Surfaces
- **Generated**: 3D pipe surfaces with proper bends applied
- **Purpose**: Visualize final pipe geometry
- **Color**: Matches system definition colors
- **Access**: Returned in `clash_results['debug_geometry']['pipe_geometry']`

#### 2. Bend Control Points
- **Generated**: Point markers at bend locations
- **Purpose**: Show exact bend positions
- **Access**: Returned in `clash_results['debug_geometry']['bend_points']`

#### 3. Clash Markers
- **Visualization**: Shows detected clash locations
- **Data**: Available in clash detection output
- **Information**: Position, overlap depth, systems involved

#### 4. Debug Output
The clash detector provides extensive console output:
```
=== CLASH DETECTION RESULTS ===
Total clashes: 15
Bends applied: 8

System: Drainage (priority: 40)
  Cluster 1: 3 clashes, max overlap: 2.5cm
    → Applying bend: offset -3.5cm
```

### Debugging Workflow

1. **Run System**: Execute in Grasshopper
2. **Check Console**: Review clash detection output
3. **Visualize Pipes**: See generated pipe surfaces in Rhino
4. **Inspect Bends**: Examine bend control points
5. **Validate**: Verify no remaining clashes
6. **Export**: Generate JSON for Revit import

### Common Issues and Solutions

**Issue**: Pipes still clashing after bend application
- **Check**: Priority settings (ensure different priorities)
- **Adjust**: Increase `safety_margin` parameter
- **Solution**: May need manual intervention for complex cases

**Issue**: Excessive bending
- **Check**: `cluster_distance` parameter (may be too small)
- **Adjust**: Increase clustering distance to group more clashes
- **Solution**: Consider reordering systems in row

**Issue**: Branches not connecting properly
- **Check**: System names match between rooms.json and system definitions
- **Debug**: Enable branch builder debug output
- **Solution**: Verify room data has correct system types

---

## Configuration

### System Definitions
File: `src/system_definitions.py`

Customize MEP systems:
```python
MEP_SYSTEMS_DATA = {
    "Drainage": {
        "radius": 4,           # cm
        "clearance_left": 1,   # cm
        "clearance_right": 1,  # cm
        "color": Color.Green,
        "priority": 40         # Lower = higher priority
    }
}
```

### Clash Detection Config
In `main.py`:
```python
config = {
    'cluster_distance': 2.0,      # Group clashes within 2m
    'overlap_threshold': 0.5,     # Minimum overlap to resolve (cm)
    'safety_margin': 1.0,         # Extra clearance (cm)
    'sample_distance': 5.0,       # Sample every 5cm
    'generate_pipes': True,       # Create 3D pipe surfaces
}
```

### Row Configuration
In `main.py`:
```python
drop_indices = []              # Systems to move to row 2
row1_order = [0,3,2,4,5,7,1]  # Reorder systems in row 1
row_clearance = 0.2           # Vertical spacing between rows (m)
```

---

## Installation & Setup

### Requirements
- **Rhino 7+** with Grasshopper
- **Python 3.x** (for standalone polygon centerline function)
- **Python Packages** (for centerline function):
  - numpy
  - scikit-image
  - scipy
  - matplotlib

### Installation Steps

1. **Clone Repository**:
```bash
git clone https://github.com/OrMosco/Morphosis.git
cd Morphosis
```

2. **Install Python Dependencies** (for centerline function):
```bash
pip install numpy scikit-image scipy matplotlib
```

3. **Configure Grasshopper Loader**:
Edit `gh_python_dev/gh_loader.py`:
```python
project_path = r"C:\Your\Path\To\Morphosis\src"
```

4. **Open Grasshopper**:
- Open `remote.gh` in Grasshopper
- Run the Python component

### Room Data Preparation

1. **Export from Revit**:
   - Use Revit API to export room data
   - Include: room ID, name, level, MEP connection points
   - Save as JSON in `data/` folder

2. **JSON Format**:
```json
[
  {
    "room_id": "L04.APT.104.A",
    "name": "Kitchen",
    "systems": [
      {
        "type": "Drainage",
        "point": [x, y, z]
      }
    ]
  }
]
```

3. **Update Path** (if needed):
   In `src/rooms.py`, update default path:
```python
json_file_path = os.path.join(project_root, 'data', 'rooms_data_floor.json')
```

---

## Testing

### Unit Tests

**Polygon Centerline Tests**:
```bash
python test_polygon_centerline.py
```

Tests include:
- Simple rectangle
- L-shaped polygon
- Complex multi-corner polygon
- Edge cases (empty, too few points)

### Manual Testing Workflow

1. **Test with Sample Data**:
   - Use provided `data/rooms_data_floor.json`
   - Run in Grasshopper
   - Verify output

2. **Visual Inspection**:
   - Check system alignment
   - Verify no clashes
   - Inspect branch connections

3. **Export Validation**:
   - Check `data/systems_output.json`
   - Verify geometry coordinates
   - Confirm metadata

### Integration Testing

1. **Revit Import Test**:
   - Export from Revit
   - Process in Morphosis
   - Import back to Revit
   - Verify alignment

---

## Performance Considerations

### Bottlenecks
1. **Clash Detection**: O(n²) for n segments
2. **Polygon Centerline**: Depends on resolution parameter
3. **Pipe Surface Generation**: Complex NURBS operations

### Optimization Strategies
1. **Reduce Sample Distance**: For clash detection (trade accuracy for speed)
2. **Lower Resolution**: For centerline (if high detail not needed)
3. **Limit Systems**: Process in batches if many systems
4. **Simplify Paths**: Use straight corridors when possible

### Typical Performance
- **10 systems, 50 rooms**: ~5-10 seconds
- **Clash detection**: ~2-5 seconds
- **Branch generation**: ~1-3 seconds
- **Export**: <1 second

---

## Extension Points

### Adding New System Types

1. **Define in** `system_definitions.py`:
```python
"New System": {
    "radius": 5,
    "clearance_left": 2,
    "clearance_right": 2,
    "color": Color.Purple,
    "priority": 45
}
```

2. **Add to** `systems_json.py`:
```python
SYSTEM_SHAPES_DIMENSIONS = {
    "New System": {
        "shape": "Pipe",
        "dimension": {"radius_cm": 5.0}
    }
}
```

3. **Update** `main.py` system_names list

### Custom Routing Rules

Extend `routing_rules.py` to implement:
- Custom path finding algorithms
- Special corridor routing
- System-specific routing logic

### Alternative Clash Resolution

Extend `clash_detector.py`:
- Implement horizontal bends
- Add combined bend strategies
- Custom priority rules

---

## Troubleshooting

### Common Errors

**"No systems to export"**
- Check: Systems loaded correctly
- Verify: system_definitions.py imported

**"Failed to generate centerline"**
- Check: Polygon has at least 3 points
- Verify: Polygon is not degenerate
- Try: Increase resolution parameter

**"Clash detection failed"**
- Check: Systems have main_line assigned
- Verify: Corridor paths generated
- Debug: Enable verbose output

**Branches not created**
- Check: System names match in room data
- Verify: Room data loaded successfully
- Debug: Print room_info in branch_builder.py

### Debug Mode

Enable detailed output:
1. Set debug flags in modules
2. Check Grasshopper Python output window
3. Use Rhino console for additional info

### Getting Help

- Check documentation: README.md, POLYGON_CENTERLINE.md
- Review examples: examples_polygon_centerline.py
- Run tests: test_polygon_centerline.py

---

## Future Enhancements

See ROADMAP.md for detailed development plan.

---

## License and Credits

**Project**: Morphosis (Dalus)
**Repository**: https://github.com/OrMosco/Morphosis
**Purpose**: Automated MEP system layout and clash detection
**Platform**: Grasshopper/Rhino with Revit integration
