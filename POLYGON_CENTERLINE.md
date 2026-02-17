# Polygon Centerline Function

## Overview

The `polygon_centerline` function computes the centerline (also known as the medial axis or skeleton) of a polygon using morphological skeletonization. This is useful for:

- **MEP System Routing**: Finding optimal paths for pipes, ducts, and cable trays through corridors and rooms
- **Path Planning**: Generating navigation paths that maintain maximum distance from walls
- **Geometric Analysis**: Understanding the structure and topology of complex spaces
- **Spatial Analysis**: Identifying the "spine" or main axis of irregular shapes

## Installation

The function requires the following Python packages:
- `numpy` - Numerical computing
- `scikit-image` - Image processing and skeletonization
- `scipy` - Scientific computing utilities
- `matplotlib` - Polygon rasterization (Path functionality)

Install via pip:
```bash
pip install numpy scikit-image scipy matplotlib
```

## Basic Usage

### Simple Example

```python
from src.polygon_centerline import polygon_centerline

# Define a rectangle
rectangle = [(0, 0), (20, 0), (20, 5), (0, 5), (0, 0)]

# Calculate centerline
centerline = polygon_centerline(rectangle, resolution=100)

# Result is a list of (x, y) tuples
print(f"Centerline has {len(centerline)} points")
```

### With 3D Coordinates

The function works with 3D points but only uses X and Y coordinates:

```python
# Polygon at specific height
polygon_3d = [(0, 0, 3.5), (10, 0, 3.5), (10, 5, 3.5), (0, 5, 3.5), (0, 0, 3.5)]

centerline = polygon_centerline(polygon_3d)
# Returns 2D points: [(x1, y1), (x2, y2), ...]
```

### Integration with Rhino/Grasshopper

For Rhino.Geometry integration:

```python
from src.polygon_centerline import polygon_centerline_from_curve, centerline_to_curve
import Rhino.Geometry as rg

# From Rhino curve
rhino_curve = ...  # Your Rhino curve
centerline_points = polygon_centerline_from_curve(rhino_curve, resolution=100)

# Convert back to Rhino curve
centerline_curve = centerline_to_curve(centerline_points)
```

## Function Parameters

### `polygon_centerline(polygon_points, resolution=100)`

**Parameters:**
- `polygon_points` (list): List of polygon vertices as:
  - `(x, y)` tuples/lists
  - `(x, y, z)` tuples/lists (Z ignored)
  - `Rhino.Geometry.Point3d` objects
  - Should form a closed polygon (automatically closed if not)

- `resolution` (int, optional): Image resolution for skeletonization. Default: 100
  - Higher values = more accurate but slower
  - Typical range: 50-200
  - For simple shapes: 50-80
  - For complex shapes: 100-150
  - For high detail: 200+

**Returns:**
- `list`: Ordered list of `(x, y)` tuples representing the centerline
- Returns empty list `[]` if:
  - Input is invalid (< 3 points)
  - Polygon has zero area
  - Skeletonization fails

## Algorithm Details

The skeletonization process:

1. **Rasterization**: Converts the polygon to a binary image
2. **Skeletonization**: Applies morphological thinning to extract the medial axis
3. **Vectorization**: Converts skeleton pixels back to coordinate points
4. **Ordering**: Attempts to order points into a continuous path

The algorithm uses scikit-image's `morphology.skeletonize()` which implements a thinning algorithm that:
- Preserves topology
- Produces single-pixel-wide skeleton
- Maintains connectivity of the original shape

## Examples

### Corridor Routing

```python
# Building corridor
corridor = [(0, 0), (50, 0), (50, 3), (0, 3), (0, 0)]
centerline = polygon_centerline(corridor, resolution=150)

# Use centerline for MEP routing
# Points represent optimal path through corridor
```

### L-Shaped Room

```python
# L-shaped room (common in apartments)
l_room = [
    (0, 0), (10, 0), (10, 5), (15, 5), 
    (15, 15), (0, 15), (0, 0)
]
centerline = polygon_centerline(l_room, resolution=120)

# Centerline follows the L-shape structure
# Useful for HVAC diffuser placement
```

### Complex Shape Analysis

```python
# Complex room with multiple corners
complex_room = [
    (0, 0), (8, 0), (8, 4), (12, 4), (12, 8),
    (16, 8), (16, 12), (12, 12), (12, 16),
    (0, 16), (0, 0)
]
centerline = polygon_centerline(complex_room, resolution=150)

# Analyze branching structure
# Identify main circulation paths
```

## Performance Considerations

- **Resolution**: Main performance factor
  - `resolution=50`: Very fast, suitable for simple shapes
  - `resolution=100`: Good balance (recommended)
  - `resolution=200`: Slower, use for complex/detailed shapes

- **Polygon Complexity**: 
  - Simple rectangles: Fast (< 0.1s)
  - Complex polygons: Moderate (0.1-0.5s)
  - Very complex with many vertices: Slower (0.5-2s)

- **Memory**: Roughly proportional to `resolution²`

## Limitations

1. **2D Only**: Works in XY plane only (Z coordinate ignored)
2. **Single Polygon**: Doesn't handle polygons with holes
3. **Simple Ordering**: Point ordering works best for simple shapes
4. **Branch Points**: Complex skeletons may have multiple branches; function returns all points but ordering may not be perfect

## Testing

Run the test suite:
```bash
python test_polygon_centerline.py
```

View examples:
```bash
python examples_polygon_centerline.py
```

## Common Use Cases in MEP Systems

### 1. Corridor Routing
Find optimal centerline for running pipes/ducts through corridors

### 2. Room Analysis
Identify main circulation paths and optimal equipment locations

### 3. Branch Planning
Plan branch connections from main runs to individual rooms

### 4. Clearance Calculation
Calculate minimum distances from walls for code compliance

### 5. Layout Optimization
Find balanced positions for sprinklers, diffusers, etc.

## Error Handling

The function handles errors gracefully:

```python
# Invalid inputs return empty list
polygon_centerline([])  # Returns []
polygon_centerline([(0, 0), (1, 1)])  # Returns [] (too few points)
polygon_centerline([(0, 0), (0, 0), (0, 0)])  # Returns [] (degenerate)
```

Always check the return value:

```python
centerline = polygon_centerline(polygon)
if centerline:
    # Process centerline
    pass
else:
    # Handle error case
    print("Failed to generate centerline")
```

## References

- Skeletonization: Zhang-Suen thinning algorithm (used by scikit-image)
- Medial Axis Transform: Lee, D. T. (1982). "Medial axis transformation of a planar shape"
- Application to MEP: Building systems routing and spatial analysis

## See Also

- `polygon_centerline_from_curve()` - For Rhino curves
- `centerline_to_curve()` - Convert centerline to Rhino curve
- Test suite: `test_polygon_centerline.py`
- Examples: `examples_polygon_centerline.py`
