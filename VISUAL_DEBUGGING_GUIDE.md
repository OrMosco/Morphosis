# Visual Debugging Guide for Pipe Bends

## Overview

This guide explains how to visualize, debug, and validate pipe bends in the Morphosis MEP system. Understanding pipe bend behavior is crucial for ensuring clash-free MEP layouts.

---

## Understanding Pipe Bends

### What Are Pipe Bends?

Pipe bends are vertical deformations applied to lower-priority MEP systems to avoid clashes with higher-priority systems. When two pipes are too close:

1. **Higher Priority System**: Stays straight (no bend)
2. **Lower Priority System**: Bends vertically to create clearance

### Bend Terminology

```
                Main Line (High Priority)
                ═════════════════════════
                     
     Branch Line                ↓ Clash detected
     (Low Priority)        ┌────┴────┐
     ─────────────────┐    │ Overlap │
                      │    └────┬────┘
                      │         ↓
                      └────┐  Bend Applied
                           │    
                           └──────  (Offset downward)
```

**Key Concepts**:
- **Clash Point**: Location where pipes intersect
- **Overlap**: How much pipes penetrate each other
- **Bend Offset**: Vertical distance to move pipe
- **Cluster**: Group of nearby clashes resolved together
- **Safety Margin**: Extra clearance beyond minimum

---

## Visual Output Components

### 1. Pipe Geometry Surfaces

**What**: 3D NURBS surfaces representing final pipe geometry with bends
**Color**: Matches system definition (e.g., green for Drainage, blue for Vent Bath)
**Location**: Returned in main output geometry

**How to View**:
```python
# In Grasshopper Python component
result, organized = main.run()

# Pipe surfaces are included in 'result'
# They appear as colored 3D surfaces in Rhino viewport
```

**Visual Characteristics**:
- Smooth cylindrical surfaces
- Visible bends as vertical curves
- Radius matches system definition
- Color-coded by system type

### 2. Bend Control Points

**What**: Point markers showing exact bend locations
**Purpose**: Identify where bends start, peak, and end
**Display**: Small point markers in 3D space

**How to Access**:
```python
# Enable in clash detection
config = {
    'generate_pipes': True,
}
clash_results = clash_detector.detect_clashes(systems, config)

# Extract bend points
bend_points = clash_results['debug_geometry'].get('bend_points', [])
```

**Point Types**:
- **Start Point**: Where bend begins
- **Peak Point**: Maximum bend offset
- **End Point**: Where pipe returns to normal

### 3. Clash Markers

**What**: Visual indicators of detected clashes
**Data**: Position, overlap amount, systems involved

**How to Enable**:
```python
# Clash data available in results
clashes_detected = clash_results['debug_data']['clashes_detected']
```

### 4. Console Output

**What**: Detailed text information about clashes and bends
**Location**: Grasshopper Python output panel

**Example Output**:
```
=== CLASH DETECTION RESULTS ===
Total clashes: 15
Bends applied: 8

=== SYSTEM: Drainage (Priority: 40) ===
Cluster 1: Located at param 0.35
  - 3 clashes in cluster
  - Max overlap: 2.5 cm
  - Offset direction: DOWN
  - Bend offset: -3.5 cm
  
Clash 1: Drainage ↔ Vent Bath
  - Point A: (-5.23, 18.45, -0.04)
  - Point B: (-5.25, 18.47, -0.12)
  - Distance: 1.2 cm
  - Overlap: 2.5 cm
```

---

## Debugging Workflow

### Step 1: Run System and Check Console

1. **Execute** Grasshopper component
2. **Review** console output for clash detection
3. **Note** which systems have clashes
4. **Check** bend application status

**What to Look For**:
- Number of clashes detected
- Which systems are involved
- Bend offsets applied
- Any errors or warnings

### Step 2: Visual Inspection in Rhino

1. **Locate** pipe surfaces in viewport
2. **Identify** bent sections visually
3. **Compare** with console output
4. **Verify** color coding

**Visual Checks**:
- Are bends smooth and continuous?
- Do bends appear at expected locations?
- Are pipe colors correct?
- Any overlapping surfaces?

### Step 3: Examine Bend Points

1. **Display** bend control points
2. **Measure** bend distances
3. **Verify** bend direction (usually downward)
4. **Check** bend smoothness

**Commands in Rhino**:
```
- Select bend point
- Use 'Distance' command to measure
- Check Z coordinates (negative = downward)
```

### Step 4: Validate Geometry

1. **Select** pipe surfaces
2. **Check** for invalid geometry
3. **Verify** surface continuity
4. **Measure** clearances

**Rhino Commands**:
```
SelBadObjects    - Find invalid geometry
What             - Check object properties
Distance         - Measure clearances
```

### Step 5: Export and Review

1. **Export** to JSON
2. **Open** `data/systems_output.json`
3. **Verify** bend counts match visual
4. **Check** geometry coordinates

---

## Common Bend Scenarios

### Scenario 1: Simple Two-Pipe Clash

**Setup**:
- Main line: Vent Bath (priority 10)
- Branch: Drainage (priority 40)
- Single clash point

**Expected Behavior**:
- Vent Bath stays straight
- Drainage bends downward
- Single smooth bend

**Debug Checklist**:
- [ ] Console shows 1 clash detected
- [ ] Bend applied to Drainage only
- [ ] Bend offset proportional to overlap
- [ ] Smooth curve visible in viewport

### Scenario 2: Multiple Clash Cluster

**Setup**:
- Main line: Sprinklers (priority 10)
- Branch: Water (priority 50)
- Multiple clashes along a section

**Expected Behavior**:
- Clashes grouped into cluster
- Single bend region created
- Bend covers all clashes in cluster
- Water pipe bends, Sprinklers straight

**Debug Checklist**:
- [ ] Console shows cluster formation
- [ ] Single bend region (not multiple bends)
- [ ] All clashes in cluster resolved
- [ ] Bend starts before first clash
- [ ] Bend ends after last clash

### Scenario 3: Three-Way Conflict

**Setup**:
- System A (priority 20)
- System B (priority 40)
- System C (priority 60)
- All three clash at same location

**Expected Behavior**:
- System A stays straight (highest priority)
- System B bends moderately
- System C bends more (lowest priority)

**Debug Checklist**:
- [ ] Priority-based resolution working
- [ ] Multiple bends at different offsets
- [ ] No remaining clashes
- [ ] Proper vertical separation

### Scenario 4: Branch-to-Branch Clash

**Setup**:
- Two room branches clash
- Different system types
- No main line involvement

**Expected Behavior**:
- Lower priority branch bends
- Higher priority branch straight
- Orthogonal connections maintained

**Debug Checklist**:
- [ ] Branch clash detected (not just main lines)
- [ ] Correct priority comparison
- [ ] Bend applied to correct branch
- [ ] Room connections still valid

---

## Parameter Tuning

### cluster_distance

**Purpose**: Groups nearby clashes into single bend region

**Range**: 0.5 - 5.0 meters

**Effect**:
- **Too Small**: Many separate bends (choppy appearance)
- **Too Large**: Unnecessarily long bend regions
- **Recommended**: 2.0 meters

**Tuning**:
```python
config = {
    'cluster_distance': 2.0,  # Adjust based on spacing
}
```

**Visual Impact**:
- Smaller = More bend regions
- Larger = Fewer, longer bends

### overlap_threshold

**Purpose**: Minimum overlap to trigger bend

**Range**: 0.1 - 2.0 cm

**Effect**:
- **Too Small**: Bends for tiny overlaps (unnecessary)
- **Too Large**: Misses significant clashes
- **Recommended**: 0.5 cm

**Tuning**:
```python
config = {
    'overlap_threshold': 0.5,  # Minimum clash to resolve
}
```

**Visual Impact**:
- Smaller = More bends
- Larger = Fewer bends (but potential clashes)

### safety_margin

**Purpose**: Extra clearance beyond minimum

**Range**: 0.5 - 3.0 cm

**Effect**:
- **Too Small**: Pipes barely clear (risky)
- **Too Large**: Excessive bending (wastes space)
- **Recommended**: 1.0 cm

**Tuning**:
```python
config = {
    'safety_margin': 1.0,  # Extra clearance
}
```

**Visual Impact**:
- Smaller = Less dramatic bends
- Larger = More pronounced bends

### sample_distance

**Purpose**: Spacing between test points on curves

**Range**: 1.0 - 10.0 cm

**Effect**:
- **Too Small**: Slow performance, more detections
- **Too Large**: May miss clashes
- **Recommended**: 5.0 cm

**Tuning**:
```python
config = {
    'sample_distance': 5.0,  # Test every 5cm
}
```

**Visual Impact**:
- No direct visual impact
- Affects detection accuracy

---

## Troubleshooting Visual Issues

### Issue: Pipes Still Overlap

**Symptoms**:
- Visual overlapping surfaces
- Console shows "clashes detected"
- Bends appear but insufficient

**Diagnosis**:
1. Check priority values (different priorities?)
2. Verify safety_margin (too small?)
3. Check overlap_threshold (too high?)

**Solutions**:
```python
# Increase safety margin
config['safety_margin'] = 2.0

# Lower overlap threshold
config['overlap_threshold'] = 0.3

# Verify priorities
print(f"System A priority: {system_a.priority}")
print(f"System B priority: {system_b.priority}")
```

### Issue: Excessive Bending

**Symptoms**:
- Pipes bend unnecessarily
- Many small bends
- System looks chaotic

**Diagnosis**:
1. cluster_distance too small
2. overlap_threshold too low
3. Too many systems in same space

**Solutions**:
```python
# Increase cluster distance
config['cluster_distance'] = 3.0

# Raise overlap threshold
config['overlap_threshold'] = 1.0

# Consider row reordering
row1_order = [0,3,2,4,5,7,1]  # Put similar systems together
```

### Issue: Sharp/Kinked Bends

**Symptoms**:
- Bends not smooth
- Visible kinks or angles
- Unrealistic geometry

**Diagnosis**:
- Pipe surface generation issue
- Insufficient curve interpolation
- Control point problems

**Solutions**:
1. Check bend control points
2. Verify NURBS surface validity
3. Increase curve degree
4. Check for duplicate points

### Issue: Invisible Bends

**Symptoms**:
- Console shows bends applied
- No visual change in viewport
- Pipe appears straight

**Diagnosis**:
- Pipe surfaces not generated
- Wrong geometry output
- Display layer issue

**Solutions**:
```python
# Ensure pipe generation enabled
config['generate_pipes'] = True

# Check if surfaces returned
if pipe_geometry:
    print(f"Generated {len(pipe_geometry)} surfaces")
else:
    print("ERROR: No pipe surfaces generated")

# Verify output
result, organized = main.run()
print(f"Total geometry objects: {len(result)}")
```

### Issue: Wrong System Bends

**Symptoms**:
- High priority system bends
- Low priority system stays straight
- Opposite of expected behavior

**Diagnosis**:
- Priority values reversed
- Comparison logic error
- System identification issue

**Solutions**:
```python
# Verify priorities (lower = higher priority)
for system in systems:
    print(f"{system.name}: priority = {system.priority}")

# Check comparison in clash_detector.py
# Should be: if segment_a.priority > segment_b.priority
```

---

## Advanced Debugging

### Enable Debug Geometry

Uncomment debug sections in `main.py`:

```python
# Add debug offset curves (before Z translation)
if debug_offset_curves:
    result.extend(debug_offset_curves)
    print(f"Added {len(debug_offset_curves)} offset curves")

# Add Z-translated curves (before bending)
if z_translated_curves:
    result.extend(z_translated_curves)
    print(f"Added {len(z_translated_curves)} Z-translated curves")

# Add bend control points
if bend_points:
    result.extend(bend_points)
    print(f"Added {len(bend_points)} bend control points")
```

### Custom Debug Layers

Create organized layers in Rhino:

```
MEP_Debug/
├── Original_Paths/          # Pre-bend geometry
├── Bend_Points/             # Bend markers
├── Clash_Locations/         # Clash positions
├── Final_Pipes/             # After bend application
└── Branch_Connections/      # Room branches
```

### Export Debug Data

Save intermediate data for analysis:

```python
import json

debug_data = {
    'clashes': [],
    'bends': [],
    'systems': []
}

# Populate with clash and bend information

with open('debug_output.json', 'w') as f:
    json.dump(debug_data, f, indent=2)
```

### Measure Clearances

Create clearance verification:

```python
def verify_clearances(systems, min_clearance=1.0):
    """Check all systems maintain minimum clearance."""
    for i, sys_a in enumerate(systems):
        for sys_b in systems[i+1:]:
            # Test distance between sys_a and sys_b
            min_dist = calculate_min_distance(sys_a, sys_b)
            required = sys_a.radius + sys_b.radius + min_clearance
            
            if min_dist < required:
                print(f"WARNING: {sys_a.name} ↔ {sys_b.name}")
                print(f"  Distance: {min_dist:.2f} cm")
                print(f"  Required: {required:.2f} cm")
                print(f"  Deficit: {required - min_dist:.2f} cm")
```

---

## Best Practices

### 1. Iterative Testing

**Workflow**:
1. Start with default parameters
2. Run and observe results
3. Identify issues
4. Adjust one parameter at a time
5. Re-run and compare
6. Document successful configurations

### 2. Visual Validation

**Checklist**:
- [ ] All pipes visible in viewport
- [ ] Colors match system definitions
- [ ] Bends appear smooth and realistic
- [ ] No visible overlaps
- [ ] Branch connections clean
- [ ] Overall layout logical

### 3. Documentation

**Record**:
- Parameter values used
- Number of clashes detected
- Bends applied per system
- Any manual interventions
- Performance metrics

### 4. Version Control

**Track**:
- System definitions
- Configuration parameters
- Room data versions
- Output geometry

### 5. Performance Monitoring

**Measure**:
- Total execution time
- Clash detection time
- Bend application time
- Export time
- Memory usage

---

## Example Debug Session

### Complete Workflow

```python
# 1. Configure with debug enabled
config = {
    'cluster_distance': 2.0,
    'overlap_threshold': 0.5,
    'safety_margin': 1.0,
    'sample_distance': 5.0,
    'generate_pipes': True,
}

# 2. Run main execution
print("Starting MEP generation...")
result, organized = main.run()

# 3. Review console output
"""
Expected output:
=== CLASH DETECTION RESULTS ===
Total clashes: 15
Bends applied: 8
...
"""

# 4. Extract debug geometry
if clash_results:
    pipe_geom = clash_results['debug_geometry'].get('pipe_geometry', [])
    bend_pts = clash_results['debug_geometry'].get('bend_points', [])
    
    print(f"\nDebug Geometry:")
    print(f"  Pipe surfaces: {len(pipe_geom)}")
    print(f"  Bend points: {len(bend_pts)}")

# 5. Validate in Rhino
# - Visual inspection of pipes
# - Check bend smoothness
# - Verify no overlaps
# - Measure clearances

# 6. Export results
systems_json.export_systems_to_json(systems, 'data/systems_output.json')

# 7. Review JSON
with open('data/systems_output.json', 'r') as f:
    output = json.load(f)
    for system_name, system_data in output.items():
        bends = system_data['main_line']['bends']
        length = system_data['main_line']['length']
        print(f"{system_name}: {bends} bends, {length:.2f}m long")
```

---

## Validation Checklist

### Before Export

- [ ] All clashes resolved (console confirms)
- [ ] Pipe surfaces generated (visible in viewport)
- [ ] Bends smooth and realistic
- [ ] Correct systems bent (priority-based)
- [ ] Branch connections intact
- [ ] No invalid geometry (SelBadObjects)
- [ ] Clearances adequate (manual spot check)
- [ ] Performance acceptable (<30 seconds)

### After Export

- [ ] JSON file created successfully
- [ ] All systems included
- [ ] Geometry coordinates valid
- [ ] Bend counts match visual
- [ ] Metadata correct (radius, priority, etc.)
- [ ] Ready for Revit import

---

## Reference

### Key Files
- `src/clash_detector.py` - Clash detection and bend logic
- `src/main.py` - Main execution and configuration
- `src/systems_json.py` - Export functionality

### Key Functions
- `detect_clashes()` - Main clash detection
- `apply_bends()` - Bend application logic
- `generate_pipe_surface()` - 3D pipe geometry creation

### Console Commands
- Check Python output in Grasshopper
- Use Rhino console for additional info
- Enable debug output in modules

### Additional Resources
- ARCHITECTURE.md - System architecture
- ROADMAP.md - Development plan
- README.md - Project overview
