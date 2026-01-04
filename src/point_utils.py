import Rhino.Geometry as rg

def explode_and_get_vertices(curve):
    """
    Explodes a curve into segments and returns the unique vertices.
    
    Args:
        curve: The input Rhino curve (Polyline or Nurbs)
        
    Returns:
        List of Point3d objects
    """
    if curve is None:
        return []

    # 1. Explode the curve into individual segments
    # This works for Polylines and composite curves
    segments = curve.DuplicateSegments()
    
    if not segments or len(segments) == 0:
        # If it couldn't explode (e.g., a single line), 
        # just return the start and end points
        return [curve.PointAtStart, curve.PointAtEnd]

    vertices = []
    
    # 2. Iterate through segments and collect start points
    for segment in segments:
        vertices.append(segment.PointAtStart)
    
    # 3. Add the very last point of the last segment to close the set
    vertices.append(segments[-1].PointAtEnd)

    return vertices

def get_segment_midpoints(curve):
    """
    Explodes the curve and returns the midpoint of every segment.
    """
    segments = curve.DuplicateSegments()
    if not segments:
        return [(curve.PointAtStart + curve.PointAtEnd) / 2]
        
    return [seg.PointAt(seg.Domain.Mid) for seg in segments]