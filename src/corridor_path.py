import Rhino.Geometry as rg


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


# Example points (as requested)
EXAMPLE_POINTS = [
    (-235.331443, -1.650412, 0),
    (-235.331443, 842.981904, 0),
    (386.015461,842.981904, 0),
    (386.015461,1842.981904, 0),
    (686.015461,1842.981904, 0)
    
]


def example_curve():
    """Convenience helper returning a curve from EXAMPLE_POINTS."""
    return curve_from_points(EXAMPLE_POINTS)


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
