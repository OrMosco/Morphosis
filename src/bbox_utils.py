import Rhino.Geometry as rg


def bounding_box_as_polyline(rectangles):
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
    """
    Lower-left corner of the bounding box.
    """
    min_pt = bbox.Min
    return rg.Point3d(min_pt.X, min_pt.Y - offset, min_pt.Z)
