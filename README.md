# Morphosis - Automated MEP System Layout & Clash Detection

**Morphosis** (also known as "Dalus") is an automated MEP (Mechanical, Electrical, Plumbing) system layout and clash detection tool for Grasshopper/Rhino with seamless Revit integration.

## 🚀 Features
- **Automated Layout Generation**: Creates organized rows of MEP systems (pipes, ducts, cable trays)
- **3D Clash Detection**: Identifies physical conflicts between systems in 3D space
- **Intelligent Bend Resolution**: Automatically applies bends to resolve clashes based on priority
- **Room-Based Routing**: Generates branch connections from main lines to individual rooms
- **Revit Integration**: Imports room data from Revit (JSON) and exports MEP geometry back to Revit
- **Polygon Centerline Extraction**: Uses skeletonization algorithms for optimal routing paths
- **Visual Debugging**: Comprehensive tools for visualizing and validating pipe bends

## 📖 Documentation

Comprehensive documentation is available to help you understand and use Morphosis:

- **[USER_GUIDE.md](USER_GUIDE.md)** - Complete user guide for Revit integration workflow
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Detailed system architecture and technical documentation
- **[VISUAL_DEBUGGING_GUIDE.md](VISUAL_DEBUGGING_GUIDE.md)** - Guide for debugging and validating pipe bends
- **[ROADMAP.md](ROADMAP.md)** - Development roadmap with schedule and future features
- **[POLYGON_CENTERLINE.md](POLYGON_CENTERLINE.md)** - Detailed documentation for centerline function

## 🎯 Quick Start

### Installation
- `src/` - Core Python modules
  - `main.py` - Main entry point
  - `clash_detector.py` - 3D clash detection logic
  - `system_item.py` - System component definitions
  - `rooms.py` - Room and branch routing logic
  - `row_builder.py` - Row layout generation
  - `system_definitions.py` - System configuration
  - `bbox_utils.py` - Bounding box utilities
  - `polygon_centerline.py` - Polygon centerline extraction using skeletonization
- `gh_python_dev/` - Grasshopper integration
  - `gh_loader.py` - Loader script for Grasshopper
- `remote.gh` - Grasshopper definition file
- `POLYGON_CENTERLINE.md` - Detailed documentation for centerline function

### Installation

1. **Clone the repository**:
```bash
git clone https://github.com/OrMosco/Morphosis.git
cd Morphosis
```

2. **Install Python dependencies** (for polygon centerline function):
```bash
pip install numpy scikit-image scipy matplotlib
```

3. **Configure Grasshopper**:
   - Update the path in `gh_python_dev/gh_loader.py` to match your local directory
   - Open `remote.gh` in Grasshopper
   - Run the Python component

### Basic Usage

1. **Prepare Room Data**: Export room data from Revit to JSON format
2. **Place JSON File**: Save to `data/rooms_data_floor.json`
3. **Run in Grasshopper**: Execute the Python component in `remote.gh`
4. **View Results**: MEP system geometry appears in Rhino viewport
5. **Export**: Generated MEP data saved to `data/systems_output.json`

For detailed workflow instructions, see [USER_GUIDE.md](USER_GUIDE.md).

## 🏗️ Architecture

Morphosis uses a modular architecture with specialized components:

### Core Modules

### Core Modules

- **`src/main.py`** - Main orchestration and execution flow
- **`src/clash_detector.py`** - 3D clash detection and bend resolution logic (~1463 lines)
- **`src/polygon_centerline.py`** - Skeletonization-based centerline extraction
- **`src/rooms.py`** - Room data loading and management
- **`src/geometry_builder.py`** - Rectangle/circle generation for system layout
- **`src/branch_builder.py`** - Room connection and branch routing
- **`src/systems_json.py`** - Export to JSON for Revit import
- **`src/system_definitions.py`** - MEP system parameters and configuration
- **`src/corridor_path.py`** - Centerline path generation along corridors

### Integration

- **`gh_python_dev/gh_loader.py`** - Grasshopper Python loader
- **`remote.gh`** - Grasshopper definition file
- **`data/`** - Input/output JSON files for Revit integration

For complete architecture documentation, see [ARCHITECTURE.md](ARCHITECTURE.md).

## 🔄 Workflow

```
┌─────────────────┐
│  Revit Building │  Export rooms and MEP connection points
│   Model (BIM)   │
└────────┬────────┘
         │ JSON
         ▼
┌─────────────────────────────────────────┐
│     Morphosis (Grasshopper/Rhino)       │
│                                         │
│  • Load room data                       │
│  • Generate MEP layout                  │
│  • Detect and resolve clashes           │
│  • Create branch connections            │
│  • Export to JSON                       │
└────────┬────────────────────────────────┘
         │ JSON
         ▼
┌─────────────────┐
│  Revit Import   │  Import MEP geometry as native families
│  MEP Systems    │
└─────────────────┘
```

## 🧪 Testing

Run the polygon centerline tests:
```bash
python test_polygon_centerline.py
```

View polygon centerline examples:
```bash
python examples_polygon_centerline.py
```

## 📊 Key Algorithms

### 1. Polygon Centerline Extraction
Uses morphological skeletonization to find optimal routing paths through corridors and rooms.

```python
from src.polygon_centerline import polygon_centerline

# Define a corridor polygon
corridor = [(0, 0), (50, 0), (50, 3), (0, 3), (0, 0)]

# Calculate centerline
centerline = polygon_centerline(corridor, resolution=100)
```

See [POLYGON_CENTERLINE.md](POLYGON_CENTERLINE.md) for details.

### 2. 3D Clash Detection
Identifies physical conflicts between pipe segments using volumetric testing:
- Segments converted to 3D polylines with radius
- Pairwise distance calculation
- Overlap detection when distance < (radius_a + radius_b)
- Clustering of nearby clashes

### 3. Priority-Based Bend Resolution
Resolves clashes by bending lower-priority systems:
- Higher priority systems (lower number) stay straight
- Lower priority systems bend vertically
- Bend magnitude based on overlap + safety margin
- Smooth NURBS surface generation

See [VISUAL_DEBUGGING_GUIDE.md](VISUAL_DEBUGGING_GUIDE.md) for debugging pipe bends.

## 🎛️ Configuration

### System Parameters
Edit `src/system_definitions.py`:
```python
MEP_SYSTEMS_DATA = {
    "Drainage": {
        "radius": 4,              # cm
        "clearance_left": 1,      # cm
        "clearance_right": 1,     # cm
        "color": Color.Green,
        "priority": 40            # Lower = higher priority
    }
}
```

### Clash Detection
Edit `src/main.py`:
```python
config = {
    'cluster_distance': 2.0,      # Group clashes within 2m
    'overlap_threshold': 0.5,     # Min overlap to resolve (cm)
    'safety_margin': 1.0,         # Extra clearance (cm)
    'sample_distance': 5.0,       # Sample every 5cm
    'generate_pipes': True,       # Create 3D surfaces
}
```

## 🤝 Contributing

Contributions are welcome! Please see [ROADMAP.md](ROADMAP.md) for planned features and development schedule.

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

[Add your license information here]

## 🙏 Acknowledgments

- Uses scikit-image for skeletonization algorithms
- Built on Rhino/Grasshopper platform
- Integrates with Autodesk Revit

## 📧 Contact

- **Repository**: https://github.com/OrMosco/Morphosis
- **Issues**: [GitHub Issues](https://github.com/OrMosco/Morphosis/issues)
- **Discussions**: [GitHub Discussions](https://github.com/OrMosco/Morphosis/discussions)

---

For detailed documentation, see:
- [USER_GUIDE.md](USER_GUIDE.md) - Complete user guide
- [ARCHITECTURE.md](ARCHITECTURE.md) - System architecture
- [VISUAL_DEBUGGING_GUIDE.md](VISUAL_DEBUGGING_GUIDE.md) - Debugging guide
- [ROADMAP.md](ROADMAP.md) - Development roadmap
- [POLYGON_CENTERLINE.md](POLYGON_CENTERLINE.md) - Centerline algorithm
