# Morphosis - Revit Integration User Guide

## Table of Contents
1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Installation](#installation)
4. [Workflow](#workflow)
5. [Export from Revit](#export-from-revit)
6. [Process in Grasshopper](#process-in-grasshopper)
7. [Import to Revit](#import-to-revit)
8. [Troubleshooting](#troubleshooting)
9. [Best Practices](#best-practices)
10. [FAQ](#faq)

---

## Overview

Morphosis provides a seamless integration between Autodesk Revit and Grasshopper/Rhino for automated MEP system layout. The workflow consists of three main steps:

```
Revit (Room Data) → Grasshopper (MEP Generation) → Revit (Import MEP)
```

### What You Can Do
- **Export** room data with MEP connection points from Revit
- **Generate** complete MEP system layouts automatically in Grasshopper
- **Import** optimized MEP geometry back into Revit as families
- **Validate** clash-free coordination before construction

### Benefits
- ⚡ **Speed**: Automate hours of manual MEP layout work
- 🎯 **Accuracy**: Ensure clash-free coordination
- 🔄 **Iteration**: Quickly test multiple layout scenarios
- 📊 **Documentation**: Generate complete MEP documentation
- 🤝 **Coordination**: Seamless BIM integration

---

## Prerequisites

### Software Requirements
- **Autodesk Revit** 2020 or later
- **Rhino 7+** with Grasshopper
- **Python** (included with Rhino)
- **Text Editor** (for JSON editing if needed)

### Skills Required
- Basic Revit knowledge
- Basic Grasshopper understanding
- Familiarity with MEP concepts
- Understanding of JSON format (helpful but not required)

### Project Requirements
- Revit model with rooms defined
- MEP connection points identified
- Building levels created
- Coordination space allocated

---

## Installation

### Step 1: Clone Repository

```bash
git clone https://github.com/OrMosco/Morphosis.git
cd Morphosis
```

Or download ZIP from GitHub and extract to your computer.

### Step 2: Configure Grasshopper

1. **Locate the repository** on your computer
2. **Open** `gh_python_dev/gh_loader.py`
3. **Update the path** to match your installation:

```python
# Change this line:
project_path = r"C:\Users\Or\Documents\dalus\src"

# To your actual path:
project_path = r"C:\Your\Path\To\Morphosis\src"
```

4. **Save** the file

### Step 3: Open Grasshopper File

1. **Launch** Rhino
2. **Type** `Grasshopper` in Rhino command line
3. **Open** `remote.gh` from the Morphosis folder
4. **Verify** the Python component loads without errors

### Step 4: Test Installation

1. **Right-click** the Python component in Grasshopper
2. **Select** "Run" or press F5
3. **Check** the output panel for errors
4. **Verify** geometry appears in Rhino viewport

If you see MEP system geometry in Rhino, installation is successful! ✅

---

## Workflow

### Complete Workflow Diagram

```
┌─────────────────────────────────────────────────────────┐
│                    PHASE 1: REVIT EXPORT                 │
├─────────────────────────────────────────────────────────┤
│ 1. Prepare Revit Model                                  │
│    - Define rooms                                        │
│    - Identify MEP connection points                      │
│    - Assign system types                                 │
│                                                           │
│ 2. Export Room Data                                      │
│    - Use Revit Dynamo or custom script                   │
│    - Generate JSON file with room data                   │
│    - Include system types and connection points          │
│                                                           │
│ 3. Save JSON File                                        │
│    - Save to Morphosis/data/ folder                      │
│    - Name: rooms_data_floor.json or similar              │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│                 PHASE 2: GRASSHOPPER PROCESSING          │
├─────────────────────────────────────────────────────────┤
│ 1. Load Room Data                                        │
│    - Grasshopper reads JSON file                         │
│    - Converts to internal format                         │
│    - Groups by system type                               │
│                                                           │
│ 2. Generate MEP Layout                                   │
│    - Create system rows                                  │
│    - Generate corridor paths                             │
│    - Create branch connections                           │
│    - Detect and resolve clashes                          │
│                                                           │
│ 3. Visualize Results                                     │
│    - View in Rhino viewport                              │
│    - Check clash resolution                              │
│    - Validate branch connections                         │
│    - Review bend locations                               │
│                                                           │
│ 4. Export MEP Data                                       │
│    - Generate systems_output.json                        │
│    - Include complete geometry                           │
│    - Add metadata and statistics                         │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│                   PHASE 3: REVIT IMPORT                  │
├─────────────────────────────────────────────────────────┤
│ 1. Prepare Revit Project                                │
│    - Open target Revit project                           │
│    - Verify levels match                                 │
│    - Prepare MEP families                                │
│                                                           │
│ 2. Import MEP Geometry                                   │
│    - Use Dynamo or custom script                         │
│    - Read systems_output.json                            │
│    - Create Revit elements                               │
│    - Assign parameters                                   │
│                                                           │
│ 3. Validate Import                                       │
│    - Check alignment with rooms                          │
│    - Verify system connections                           │
│    - Run Revit clash detection                           │
│    - Review coordination                                 │
└─────────────────────────────────────────────────────────┘
```

---

## Export from Revit

### Method 1: Using Dynamo (Recommended)

Dynamo provides a visual programming interface for Revit data extraction.

#### Create Dynamo Script

1. **Open Dynamo** in Revit (Manage tab → Dynamo)

2. **Create Script** with these nodes:

```
[All Elements of Category: Rooms]
    ↓
[Element.GetParameterValueByName]
    - "Number"
    - "Name"
    - "Level"
    ↓
[Element.BoundingBox]
    ↓
[BoundingBox.Center] (for room center)
    ↓
[Python Script] (format to JSON)
    ↓
[File.WriteText] → Export JSON
```

#### Python Script Node

```python
# Sample Dynamo Python script
import clr
clr.AddReference('RevitAPI')
from Autodesk.Revit.DB import *
import json

# Get rooms from input
rooms = IN[0]

# Format data
rooms_data = []
for room in rooms:
    room_dict = {
        "room_id": room.Number,
        "name": room.Name,
        "level": room.Level.Name,
        "systems": []  # Add your MEP connection points
    }
    rooms_data.append(room_dict)

# Output JSON string
OUT = json.dumps(rooms_data, indent=2, ensure_ascii=False)
```

3. **Run Script** and verify JSON output
4. **Save** to `Morphosis/data/rooms_data_floor.json`

### Method 2: Manual JSON Creation

For small projects, you can create the JSON file manually.

#### JSON Structure

```json
[
  {
    "room_id": "L04.APT.104.A",
    "name": "Kitchen",
    "level": "Level 4",
    "systems": [
      {
        "type": "Drainage",
        "point": [10.5, 25.3, 0.0]
      },
      {
        "type": "Water",
        "point": [10.8, 25.3, 0.0]
      },
      {
        "type": "Gas",
        "point": [11.1, 25.3, 0.0]
      },
      {
        "type": "Vent Kitchens",
        "point": [10.5, 25.6, 0.0]
      }
    ]
  },
  {
    "room_id": "L04.APT.105.A",
    "name": "Bathroom",
    "level": "Level 4",
    "systems": [
      {
        "type": "Drainage",
        "point": [15.2, 28.1, 0.0]
      },
      {
        "type": "Water",
        "point": [15.5, 28.1, 0.0]
      },
      {
        "type": "Vent Bath",
        "point": [15.2, 28.4, 0.0]
      }
    ]
  }
]
```

#### Field Descriptions

| Field | Type | Description | Required |
|-------|------|-------------|----------|
| `room_id` | String | Unique room identifier from Revit | Yes |
| `name` | String | Human-readable room name | Yes |
| `level` | String | Building level name | Optional |
| `systems` | Array | MEP systems in this room | Yes |
| `systems[].type` | String | System type (must match definitions) | Yes |
| `systems[].point` | Array[3] | XYZ coordinates in model units | Yes |

#### System Types

Must match exactly (case-sensitive):
- `"Drainage"`
- `"Drainage HVAC"`
- `"Water"`
- `"Gas"`
- `"Vent Bath"`
- `"Vent Kitchens"`
- `"Sprinklers"`
- `"Electrical"`
- `"Communication"`

#### Coordinate System

- **Units**: Meters (or your Rhino model units)
- **Origin**: Relative to your building model
- **Z-coordinate**: Usually 0 for single floor (will be adjusted automatically)
- **Direction**: Same as Revit coordinate system

### Method 3: Custom Revit Plugin

For production use, consider developing a custom Revit plugin.

#### Plugin Features
- Direct Revit API access
- Automatic coordinate transformation
- MEP family detection
- Batch processing
- Error validation
- One-click export

#### Development Resources
- Revit API documentation: https://www.revitapidocs.com/
- RevitPythonShell: For prototyping
- pyRevit: Python framework for Revit

---

## Process in Grasshopper

### Step 1: Load Room Data

1. **Open** `remote.gh` in Grasshopper
2. **Verify** path in gh_loader.py is correct
3. **Check** that JSON file exists in `data/` folder
4. **Run** the Python component

The system will automatically:
- Load room data from JSON
- Parse and validate data
- Group systems by type
- Convert coordinates to Rhino space

### Step 2: Configure Systems

Edit `src/system_definitions.py` to customize:

```python
MEP_SYSTEMS_DATA = {
    "Drainage": {
        "radius": 4,              # cm - pipe radius
        "clearance_left": 1,      # cm - left clearance
        "clearance_right": 1,     # cm - right clearance
        "color": Color.Green,     # Display color
        "priority": 40            # Lower = higher priority
    },
    # ... more systems
}
```

**Key Parameters**:
- **radius**: Pipe/duct outer radius in cm
- **clearance**: Space needed around system
- **priority**: For clash resolution (lower value = higher priority)
- **color**: Visual representation in Rhino

### Step 3: Configure Layout

Edit `src/main.py` to adjust layout:

```python
# === CONFIGURATION ===
drop_indices = []              # Systems to move to row 2
row1_order = [0,3,2,4,5,7,1]  # Reorder row 1 systems
row_clearance = 0.2           # Vertical spacing (m)
```

**Options**:
- **drop_indices**: List of system indices to move to second row
- **row1_order**: Reorder systems (indices from 0-8)
- **row_clearance**: Vertical spacing between rows

### Step 4: Configure Clash Detection

Edit clash detection parameters in `main.py`:

```python
config = {
    'cluster_distance': 2.0,      # Group clashes within 2m
    'overlap_threshold': 0.5,     # Min overlap to resolve (cm)
    'safety_margin': 1.0,         # Extra clearance (cm)
    'sample_distance': 5.0,       # Sample every 5cm
    'generate_pipes': True,       # Create 3D surfaces
}
```

### Step 5: Run and Visualize

1. **Click** Run (or press F5) on the Python component
2. **Wait** for processing (typically 5-30 seconds)
3. **View** results in Rhino viewport

**What You Should See**:
- System rectangles and circles (2D layout)
- Main corridor paths (3D curves)
- Branch connections to rooms
- Pipe surfaces with bends (if enabled)
- Color-coded by system type

### Step 6: Review Console Output

Check the Grasshopper Python output panel:

```
=== CLASH DETECTION RESULTS ===
Total clashes: 15
Bends applied: 8

System: Drainage (priority: 40)
  Cluster 1: 3 clashes, max overlap: 2.5cm
    → Applying bend: offset -3.5cm

=== SYSTEMS EXPORTED TO JSON ===
Output file: /path/to/data/systems_output.json
Total systems: 9
Systems with main lines: 9
Total branches: 45
Total system length: 342.5m
```

### Step 7: Validate Results

**Visual Checks**:
- [ ] All systems visible and color-coded
- [ ] No visible pipe overlaps
- [ ] Branch connections reach rooms
- [ ] Bends appear smooth
- [ ] Layout looks reasonable

**Data Checks**:
- [ ] Console shows successful clash resolution
- [ ] JSON file generated in data/ folder
- [ ] No error messages
- [ ] Statistics make sense

### Step 8: Iterate if Needed

If results are not satisfactory:

1. **Adjust Parameters**: Modify system definitions or layout
2. **Reorder Systems**: Change row arrangement
3. **Modify Priorities**: Adjust which systems bend
4. **Update Room Data**: Fix incorrect connection points
5. **Re-run**: Click Run again to regenerate

---

## Import to Revit

### Method 1: Using Dynamo (Recommended)

#### Import Script Structure

```
[File.ReadText] → systems_output.json
    ↓
[Python Script] → Parse JSON
    ↓
[Create Pipes/Ducts] → For each system
    ↓
[Set Parameters] → Assign properties
    ↓
[Create Families] → Native Revit families
```

#### Python Script for Import

```python
import clr
clr.AddReference('RevitAPI')
clr.AddReference('RevitAPIUI')
from Autodesk.Revit.DB import *
from Autodesk.Revit.DB.Plumbing import *
from Autodesk.Revit.DB.Mechanical import *
import json

# Read JSON
json_text = IN[0]
data = json.loads(json_text)

# Get document
doc = __revit__.ActiveUIDocument.Document

# Start transaction
t = Transaction(doc, "Import MEP Systems")
t.Start()

created_elements = []

try:
    for system_name, system_data in data.items():
        # Get main line geometry
        main_geometry = system_data['main_line']['geometry']
        
        # Create points list
        points = []
        for coord in main_geometry:
            pt = XYZ(coord[0], coord[1], coord[2])
            points.append(pt)
        
        # Create pipe/duct
        if system_data['metadata']['shape'] == 'Pipe':
            # Create pipe
            pipe_type = # Get from document
            level = # Get from document
            
            for i in range(len(points) - 1):
                pipe = Pipe.Create(doc, pipe_type.Id, level.Id, 
                                   points[i], points[i+1])
                
                # Set diameter
                radius_m = system_data['metadata']['dimension']['radius_cm'] / 100.0
                diameter_ft = radius_m * 2 * 3.28084  # Convert to feet
                pipe.get_Parameter(BuiltInParameter.RBS_PIPE_DIAMETER_PARAM).Set(diameter_ft)
                
                created_elements.append(pipe)
        
        # Similar for branches
        # ...
    
    t.Commit()
    OUT = f"Created {len(created_elements)} MEP elements"
    
except Exception as e:
    t.RollBack()
    OUT = f"Error: {str(e)}"
```

### Method 2: Manual Import

For small projects or testing:

1. **Open** systems_output.json in text editor
2. **Copy** coordinates for each system
3. **Create** pipes/ducts manually in Revit
4. **Use** coordinates to place elements
5. **Verify** alignment with rooms

### Method 3: Custom Revit Plugin

For production workflow, develop a dedicated import plugin.

#### Plugin Features
- Read JSON file automatically
- Map to appropriate MEP families
- Handle all system types
- Set correct parameters
- Organize by system type
- Validate coordinates
- Error handling and reporting

---

## Troubleshooting

### Common Issues

#### Issue 1: JSON File Not Found

**Error**: "File not found: rooms_data_floor.json"

**Solutions**:
1. Check file is in correct location: `Morphosis/data/`
2. Verify filename matches exactly (case-sensitive)
3. Update path in `rooms.py` if needed
4. Check file permissions

#### Issue 2: System Type Mismatch

**Error**: "System type 'drainage' not found"

**Solutions**:
1. Check system names match exactly (case-sensitive)
2. Valid types: "Drainage", "Water", "Gas", etc.
3. Update system_definitions.py if adding custom types
4. Verify JSON uses correct names

#### Issue 3: No Geometry Generated

**Symptom**: Empty Rhino viewport

**Solutions**:
1. Check console for error messages
2. Verify room data loaded correctly
3. Confirm gh_loader.py path is correct
4. Try running test_polygon_centerline.py
5. Check Python environment

#### Issue 4: Clashes Not Resolved

**Symptom**: Pipes still overlapping

**Solutions**:
1. Check systems have different priorities
2. Increase safety_margin in config
3. Lower overlap_threshold
4. Verify clash detection ran (check console)
5. Consider manual reordering

#### Issue 5: Branches Not Connecting

**Symptom**: No branch lines visible

**Solutions**:
1. Verify room data has connection points
2. Check system names match between rooms and definitions
3. Enable branch builder debug output
4. Verify main lines generated correctly
5. Check Z-coordinate alignment

#### Issue 6: Import Fails in Revit

**Error**: Various Revit API errors

**Solutions**:
1. Verify JSON file format is correct
2. Check coordinate units match
3. Ensure MEP families exist in project
4. Verify level names match
5. Check Revit API version compatibility
6. Test with simpler geometry first

### Debug Mode

Enable detailed debugging:

1. **In Grasshopper**:
```python
# Uncomment debug sections in main.py
print(f"Debug: {variable_name}")
```

2. **In Rhino Console**:
   - View → Panels → Command History
   - See detailed Python output

3. **Check Files**:
   - View generated JSON files
   - Validate JSON format online
   - Compare with sample data

### Getting Help

If issues persist:

1. **Check Documentation**:
   - README.md
   - ARCHITECTURE.md
   - VISUAL_DEBUGGING_GUIDE.md
   - This guide

2. **Review Examples**:
   - Sample JSON files in data/
   - Test scripts
   - Example outputs

3. **Community Support**:
   - GitHub Issues
   - GitHub Discussions
   - Project repository

4. **Error Reporting**:
   - Include error messages
   - Provide sample data (if not confidential)
   - Describe steps to reproduce
   - System information (Revit/Rhino versions)

---

## Best Practices

### Data Preparation

#### In Revit
1. **Clean Room Model**:
   - Verify all rooms placed correctly
   - Check room boundaries are closed
   - Ensure proper level assignment
   - Validate room names/numbers

2. **MEP Connection Points**:
   - Use consistent coordinate system
   - Place points at actual connection locations
   - Group related systems together
   - Document connection logic

3. **Coordinate System**:
   - Use project base point
   - Maintain consistent units
   - Document transformations needed
   - Test with small area first

#### In JSON
1. **Data Validation**:
   - Use JSON validator to check format
   - Verify all required fields present
   - Check coordinate ranges reasonable
   - Test with sample before full export

2. **Organization**:
   - Group rooms by floor/zone
   - Use consistent naming conventions
   - Include metadata (date, project, etc.)
   - Comment complex sections

3. **Version Control**:
   - Keep backups of working versions
   - Document changes between versions
   - Use meaningful filenames
   - Track corresponding Revit versions

### Processing in Grasshopper

1. **Start Simple**:
   - Test with single floor first
   - Use subset of systems
   - Verify basic functionality
   - Gradually add complexity

2. **Iterative Approach**:
   - Run frequently during development
   - Save working configurations
   - Document parameter changes
   - Compare results between runs

3. **Validation**:
   - Always check console output
   - Visually inspect all systems
   - Verify branch connections
   - Measure critical clearances
   - Export and review JSON

4. **Performance**:
   - Process floors separately for large projects
   - Reduce sample_distance for faster runs
   - Use lower resolution for testing
   - Optimize after validation

### Importing to Revit

1. **Preparation**:
   - Back up Revit project
   - Create test project for import
   - Prepare MEP families
   - Set up worksets if needed

2. **Import Process**:
   - Import small section first
   - Verify alignment immediately
   - Check one system at a time
   - Validate parameters set correctly

3. **Validation**:
   - Run Revit clash detection
   - Check system connections
   - Verify level assignments
   - Review schedules and reports

4. **Documentation**:
   - Document import settings used
   - Keep copy of source JSON
   - Note any manual adjustments
   - Track Revit family versions

### Project Workflow

1. **Initial Setup** (1-2 hours):
   - Install Morphosis
   - Configure paths
   - Test with sample data
   - Verify full workflow

2. **Data Preparation** (2-4 hours):
   - Export room data from Revit
   - Validate JSON format
   - Test import in Grasshopper
   - Refine if needed

3. **Processing** (1-2 hours):
   - Configure systems
   - Run layout generation
   - Review and iterate
   - Validate clash resolution

4. **Import to Revit** (2-4 hours):
   - Prepare Revit project
   - Import MEP geometry
   - Validate coordination
   - Generate documentation

5. **Total Time**: 6-12 hours for typical floor

---

## FAQ

### General Questions

**Q: What units does Morphosis use?**
A: Internal calculations use centimeters for pipe radii and meters for coordinates. Coordinates should match your Rhino model units.

**Q: Can I use imperial units?**
A: Yes, but you'll need to configure coordinate transformation. The system works in any units as long as you're consistent.

**Q: How many systems can I process at once?**
A: Currently optimized for up to 10 systems. More systems will work but may be slower.

**Q: What Revit versions are supported?**
A: Revit 2020 or later. API compatibility may vary slightly between versions.

**Q: Is internet connection required?**
A: No, Morphosis runs entirely offline. Only initial GitHub download requires internet.

### Technical Questions

**Q: Why are my pipes bending incorrectly?**
A: Check priority values - lower priority systems should bend, not higher. Verify priorities are different between clashing systems.

**Q: How do I add a custom system type?**
A: Edit `system_definitions.py` to add new system, and update `systems_json.py` with shape/dimension info.

**Q: Can I process multiple floors?**
A: Yes, but currently you need to process each floor separately. Multi-floor support is planned (see ROADMAP.md).

**Q: How do I change bend direction?**
A: Currently only vertical bends supported. Horizontal bends are planned for future release.

**Q: Can I customize the routing algorithm?**
A: Yes, extend `routing_rules.py` or `corridor_path.py`. See ARCHITECTURE.md for details.

### Workflow Questions

**Q: Do I need to learn Python?**
A: Basic Python knowledge helps but isn't required for standard usage. Only needed for customization.

**Q: How long does processing take?**
A: Typical floor (50 rooms, 10 systems): 5-30 seconds. Larger projects may take longer.

**Q: Can I modify the generated geometry?**
A: Yes, edit the systems_output.json or modify geometry in Rhino before export.

**Q: How do I handle specialty systems?**
A: Add custom system definitions or extend the code for specific requirements.

**Q: Can I use this for design variations?**
A: Yes! Change parameters and re-run to quickly test different layouts.

### Integration Questions

**Q: Does this replace Revit MEP tools?**
A: No, it complements them. Use for initial layout, then refine in Revit.

**Q: Can I import back to other BIM platforms?**
A: Currently optimized for Revit, but JSON format can be adapted for other platforms.

**Q: Does it work with Navisworks?**
A: Export from Revit to Navisworks after import for clash detection and coordination.

**Q: Can I use with existing MEP models?**
A: Yes, import existing MEP as reference and coordinate new systems with them.

---

## Additional Resources

### Documentation
- **README.md**: Project overview and quick start
- **ARCHITECTURE.md**: Detailed system architecture
- **VISUAL_DEBUGGING_GUIDE.md**: Debug pipe bends and clashes
- **ROADMAP.md**: Development plan and future features
- **POLYGON_CENTERLINE.md**: Centerline algorithm documentation

### Examples
- **data/rooms_data_floor.json**: Sample room data
- **data/systems_output.json**: Sample output
- **examples_polygon_centerline.py**: Centerline examples
- **test_polygon_centerline.py**: Test cases

### External Resources
- Revit API Documentation: https://www.revitapidocs.com/
- Grasshopper Primer: https://grasshopperprimer.com/
- Rhino.Python Guides: https://developer.rhino3d.com/guides/rhinopython/
- MEP Standards: NFPA, NEC, IPC, IMC codes

### Community
- GitHub Repository: https://github.com/OrMosco/Morphosis
- Issues: Report bugs and request features
- Discussions: Ask questions and share knowledge
- Pull Requests: Contribute improvements

---

## Support

For additional help:

1. **Documentation**: Review all documentation files
2. **Examples**: Study sample data and outputs
3. **Community**: Ask in GitHub Discussions
4. **Issues**: Report bugs on GitHub
5. **Email**: Contact project maintainers

---

## Appendix A: Complete JSON Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "Morphosis Room Data",
  "type": "array",
  "items": {
    "type": "object",
    "required": ["room_id", "name", "systems"],
    "properties": {
      "room_id": {
        "type": "string",
        "description": "Unique room identifier"
      },
      "name": {
        "type": "string",
        "description": "Human-readable room name"
      },
      "level": {
        "type": "string",
        "description": "Building level name (optional)"
      },
      "systems": {
        "type": "array",
        "description": "MEP systems in this room",
        "items": {
          "type": "object",
          "required": ["type", "point"],
          "properties": {
            "type": {
              "type": "string",
              "enum": [
                "Drainage",
                "Drainage HVAC",
                "Water",
                "Gas",
                "Vent Bath",
                "Vent Kitchens",
                "Sprinklers",
                "Electrical",
                "Communication"
              ]
            },
            "point": {
              "type": "array",
              "description": "XYZ coordinates [x, y, z]",
              "minItems": 3,
              "maxItems": 3,
              "items": {
                "type": "number"
              }
            }
          }
        }
      }
    }
  }
}
```

## Appendix B: System Parameters Reference

| System | Radius (cm) | Priority | Shape | Typical Use |
|--------|-------------|----------|-------|-------------|
| Vent Bath | 12.5 | 30 | Duct | Bathroom exhaust |
| Vent Kitchens | 7.5 | 20 | Pipe | Kitchen ventilation |
| Drainage HVAC | 2.0 | 30 | Pipe | HVAC condensate |
| Drainage | 5.5 | 40 | Pipe | Wastewater |
| Water | 0.8 | 50 | Pipe | Potable water |
| Gas | 0.8 | 60 | Pipe | Natural gas |
| Sprinklers | 2.5 | 10 | Pipe | Fire suppression |
| Electrical | 3.0 | 70 | Tray | Power distribution |
| Communication | 2.0 | 80 | Duct | Data/telecom |

---

*Last Updated: 2026-02-17*
*Version: 1.0*
