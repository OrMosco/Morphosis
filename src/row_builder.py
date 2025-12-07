import Rhino.Geometry as rg


def create_rectangle_row(start_point, sizes):
    """
    Build a horizontal row of rectangles going downward (negative Y).
    sizes = list of (width, height)
    """

    rectangles = []
    x = start_point.X
    y = start_point.Y
    z = start_point.Z

    for width, height in sizes:

        p0 = rg.Point3d(x, y, z)
        p1 = rg.Point3d(x + width, y, z)
        p2 = rg.Point3d(x + width, y - height, z)
        p3 = rg.Point3d(x, y - height, z)

        poly = rg.Polyline([p0, p1, p2, p3, p0])
        rectangles.append(poly.ToNurbsCurve())

        x += width

    return rectangles
