"""
Handles rectangle, circle, and bounding box geometry creation for MEP systems.
"""
import Rhino.Geometry as rg


def create_system_row(systems, start_point, excluded_indices=None):
    """
    Create rectangles and circles for a row of systems.
    
    Args:
        systems: List of SystemItem objects
        start_point: Starting Point3d for the row
        excluded_indices: List of system indices to skip
    
    Returns:
        (rectangles, circles, colors, end_x)
    """
    if excluded_indices is None:
        excluded_indices = []
    
    rectangles = []
    circles = []
    colors = []
    
    x = start_point.X
    y = start_point.Y
    
    for i, system in enumerate(systems):
        if i in excluded_indices:
            continue
            
        width, height = system.get_size()
        
        # Create rectangle
        p0 = rg.Point3d(x, y, 0)
        p1 = rg.Point3d(x + width, y, 0)
        p2 = rg.Point3d(x + width, y - height, 0)
        p3 = rg.Point3d(x, y - height, 0)
        poly = rg.Polyline([p0, p1, p2, p3, p0])
        system.rectangle = poly.ToNurbsCurve()
        rectangles.append(system.rectangle)
        
        # Create circle
        center = system.get_circle_center(x, y)
        circle = rg.Circle(center, system.radius)
        system.circle = circle.ToNurbsCurve()
        circles.append(system.circle)
        colors.append(system.color)
        
        x += width
    
    return rectangles, circles, colors, x


def bounding_box_as_polyline(rectangles):
    """Create bounding box polyline from list of rectangle curves."""
    if not rectangles:
        return None, None

    all_pts = []
    for rect in rectangles:
        for pt in rect.Points:
            all_pts.append(pt.Location)

    bbox = rg.BoundingBox(all_pts)

    corners = [
        bbox.Corner(True, True, True),
        bbox.Corner(False, True, True),
        bbox.Corner(False, False, True),
        bbox.Corner(True, False, True),
        bbox.Corner(True, True, True)
    ]

    return bbox, rg.Polyline(corners).ToNurbsCurve()


def bottom_left_start_point(bbox, offset=0):
    """Get bottom-left corner of bbox with optional offset."""
    min_pt = bbox.Min
    return rg.Point3d(min_pt.X, min_pt.Y - offset, min_pt.Z)
