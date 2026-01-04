import Rhino.Geometry as rg
import json
import os
from point_utils import explode_and_get_vertices


def curve_from_points(points):
    """Create a curve from an ordered list of points.

    Args:
        points: Iterable of either:
            - (x, y, z) tuples/lists, or
            - Rhino.Geometry.Point3d

    Returns:
        Rhino.Geometry.NurbsCurve: A NurbsCurve created from the polyline.
        Returns None if fewer than 2 points are provided.
    """
    if not points:
        return None

    pts = []
    for p in points:
        if isinstance(p, rg.Point3d):
            pts.append(p)
        else:
            x, y, z = p
            pts.append(rg.Point3d(float(x), float(y), float(z)))

    if len(pts) < 2:
        return None

    return rg.Polyline(pts).ToNurbsCurve()


# Hardcoded fallback points
_FALLBACK_POINTS = [
    (-235.331443, -1.650412, 0),
    (-235.331443, 842.981904, 0),
    (386.015461,842.981904, 0),
    (386.015461,1842.981904, 0),
    (686.015461,1842.981904, 0)
]

def _get_example_points():
    """Get vertices from curve if available, otherwise use fallback points."""
    try:
        # Try to load points from JSON file
        json_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'user_corridor_path.json')
        if os.path.exists(json_path):
            with open(json_path, 'r') as f:
                data = json.load(f)
                # Extract (x, y, z) tuples from JSON
                json_points = [(item['x'], item['y'], item['z']) for item in data]
                if json_points:
                    # Create a curve from JSON points
                    temp_curve = curve_from_points(json_points)
                    if temp_curve:
                        # Extract vertices
                        vertices = explode_and_get_vertices(temp_curve)
                        if vertices and len(vertices) > 0:
                            # Convert Point3d to tuples
                            return [(pt.X, pt.Y, pt.Z) for pt in vertices]
    except:
        pass
    
    try:
        # Fallback: Create a curve from hardcoded fallback points
        temp_curve = curve_from_points(_FALLBACK_POINTS)
        if temp_curve:
            # Try to extract vertices
            vertices = explode_and_get_vertices(temp_curve)
            if vertices and len(vertices) > 0:
                # Convert Point3d to tuples
                return [(pt.X, pt.Y, pt.Z) for pt in vertices]
    except:
        pass
    # Final fallback to hardcoded points
    return _FALLBACK_POINTS

# Example points - dynamically fetched to allow JSON updates
def get_example_points():
    """Get the current example points (refreshes from JSON each time)."""
    return _get_example_points()

# For backward compatibility - but this won't refresh automatically
EXAMPLE_POINTS = _get_example_points()


def example_curve():
    """Convenience helper returning a curve from current example points."""
    return curve_from_points(get_example_points())


def copy_curve_to_point(curve, target_point):
    """Copy a curve and translate it so its start point is at target_point.
    
    Args:
        curve: A Rhino curve to copy
        target_point: Point3d or (x, y, z) tuple for the new start point
    
    Returns:
        The translated curve copy
    """
    if curve is None:
        return None
    
    # Convert target to Point3d if needed
    if not isinstance(target_point, rg.Point3d):
        target_point = rg.Point3d(target_point[0], target_point[1], target_point[2])
    
    # Duplicate the curve
    new_curve = curve.DuplicateCurve()
    
    # Calculate translation vector from curve start to target
    start_pt = new_curve.PointAtStart
    translation = target_point - start_pt
    
    # Apply translation
    new_curve.Translate(translation)
    
    return new_curve


def create_offset_curves(base_curve, offset_distances, plane=None):
    """Create offset curves at specified distances.
    
    Args:
        base_curve: The curve to offset
        offset_distances: List of distances to offset (positive = right side of curve)
        plane: Plane for offset operation (default: WorldXY)
    
    Returns:
        List of offset curves
    """
    if base_curve is None or not offset_distances:
        return []
    
    # Check if curve is planar
    if not base_curve.IsPlanar():
        return []
    
    if plane is None:
        plane = rg.Plane.WorldXY
    
    offset_curves = []
    
    # Get tolerance from document if available, otherwise use default
    try:
        import scriptcontext as sc
        tol = sc.doc.ModelAbsoluteTolerance
    except:
        tol = 0.01
    
    for distance in offset_distances:
        # Offset returns a list of curves
        offsets = base_curve.Offset(
            plane,                              # Plane
            distance,                           # Distance
            tol,                                # Tolerance
            rg.CurveOffsetCornerStyle.Sharp
        )
        
        if offsets and len(offsets) > 0:
            offset_curves.append(offsets[0])
    
    return offset_curves
