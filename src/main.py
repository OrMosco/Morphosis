import Rhino.Geometry as rg
import importlib

try:
    import system_definitions
    importlib.reload(system_definitions) # Force reload to get latest changes
except ImportError:
    # Fallback if file not found or running outside GH context
    system_definitions = None


# ---------------------------------------------------------
# SystemItem class (inline)
# ---------------------------------------------------------
class SystemItem:
    """
    Represents one MEP system slice, defined by:
    - radius of the circle (controls height)
    - clearance left/right (controls width)
    - color (for visualization)
    """

    def __init__(self, radius, clearance_left, clearance_right, color=None):
        self.radius = radius
        self.clearance_left = clearance_left
        self.clearance_right = clearance_right
        self.color = color

    def get_size(self):
        """
        Returns (width, height) of the rectangle
        """
        height = self.radius * 2
        width = height + self.clearance_left + self.clearance_right
        return (width, height)
    
    def get_circle_center(self, rect_start_x, rect_start_y):
        """
        Returns the center point for the circle within its rectangle
        """
        width, height = self.get_size()
        # Center the circle horizontally within the rectangle
        center_x = rect_start_x + width / 2
        # Center the circle vertically within the rectangle (remember rectangles go downward)
        center_y = rect_start_y - height / 2
        return rg.Point3d(center_x, center_y, 0)


# ---------------------------------------------------------
# Rectangle row creation (inline)
# ---------------------------------------------------------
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


# ---------------------------------------------------------
# Bounding box utilities (inline)
# ---------------------------------------------------------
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


def create_circles_for_systems(systems, start_point, drop_indices):
    """
    Create circles for system items in their rectangles
    Returns (circles_row1, circles_row2)
    """
    circles_row1 = []
    circles_row2 = []
    
    # Calculate circles for first row (systems not dropped)
    x = start_point.X
    y = start_point.Y
    
    for i, system in enumerate(systems):
        if i not in drop_indices:
            center = system.get_circle_center(x, y)
            circle = rg.Circle(center, system.radius)
            circles_row1.append(circle.ToNurbsCurve())
            
            width, _ = system.get_size()
            x += width
    
    return circles_row1, circles_row2


def create_dimension_bars(bbox1, bbox2, row_clearance, dim_offset=-20):
    """
    Create dimension bars on the left side showing row heights and clearance
    dim_offset: how far to the left to place the dimension bars (negative value)
    """
    dimensions = []
    
    # Row 1 height dimension
    row1_top = bbox1.Max.Y
    row1_bottom = bbox1.Min.Y
    dim_x = bbox1.Min.X + dim_offset
    
    # Row 1 dimension line
    dim_line1 = rg.Line(rg.Point3d(dim_x, row1_top, 0), rg.Point3d(dim_x, row1_bottom, 0))
    dimensions.append(dim_line1.ToNurbsCurve())
    
    # Row 1 extension lines
    ext1_top = rg.Line(rg.Point3d(dim_x - 2, row1_top, 0), rg.Point3d(dim_x + 2, row1_top, 0))
    ext1_bottom = rg.Line(rg.Point3d(dim_x - 2, row1_bottom, 0), rg.Point3d(dim_x + 2, row1_bottom, 0))
    dimensions.extend([ext1_top.ToNurbsCurve(), ext1_bottom.ToNurbsCurve()])
    
    # Clearance dimension (if there's a second row)
    if bbox2 is not None:
        clearance_top = row1_bottom
        clearance_bottom = bbox2.Max.Y
        dim_x_clear = dim_x - 10  # Offset clearance dimension further left
        
        # Clearance dimension line
        dim_clear = rg.Line(rg.Point3d(dim_x_clear, clearance_top, 0), rg.Point3d(dim_x_clear, clearance_bottom, 0))
        dimensions.append(dim_clear.ToNurbsCurve())
        
        # Clearance extension lines
        ext_clear_top = rg.Line(rg.Point3d(dim_x_clear - 2, clearance_top, 0), rg.Point3d(dim_x_clear + 2, clearance_top, 0))
        ext_clear_bottom = rg.Line(rg.Point3d(dim_x_clear - 2, clearance_bottom, 0), rg.Point3d(dim_x_clear + 2, clearance_bottom, 0))
        dimensions.extend([ext_clear_top.ToNurbsCurve(), ext_clear_bottom.ToNurbsCurve()])
        
        # Row 2 height dimension
        row2_top = bbox2.Max.Y
        row2_bottom = bbox2.Min.Y
        
        # Row 2 dimension line
        dim_line2 = rg.Line(rg.Point3d(dim_x, row2_top, 0), rg.Point3d(dim_x, row2_bottom, 0))
        dimensions.append(dim_line2.ToNurbsCurve())
        
        # Row 2 extension lines
        ext2_top = rg.Line(rg.Point3d(dim_x - 2, row2_top, 0), rg.Point3d(dim_x + 2, row2_top, 0))
        ext2_bottom = rg.Line(rg.Point3d(dim_x - 2, row2_bottom, 0), rg.Point3d(dim_x + 2, row2_bottom, 0))
        dimensions.extend([ext2_top.ToNurbsCurve(), ext2_bottom.ToNurbsCurve()])
    
    return dimensions


def run():

    # Load system definitions
    if system_definitions:
        data = system_definitions.MEP_SYSTEMS_DATA
    else:
        # Fallback data if file not found
        import clr
        clr.AddReference("System.Drawing")
        from System.Drawing import Color
        data = {
            "Supply Air": {"radius": 6, "clearance_left": 2, "clearance_right": 2, "color": Color.Blue},
            "Return Air": {"radius": 6, "clearance_left": 2, "clearance_right": 2, "color": Color.Magenta},
            "Exhaust Air": {"radius": 5, "clearance_left": 2, "clearance_right": 2, "color": Color.Yellow},
            "Sanitary": {"radius": 4, "clearance_left": 1, "clearance_right": 1, "color": Color.Green},
            "Storm": {"radius": 4, "clearance_left": 1, "clearance_right": 1, "color": Color.Purple},
            "Fire Protection": {"radius": 3, "clearance_left": 1, "clearance_right": 1, "color": Color.Red},
            "Electrical": {"radius": 2, "clearance_left": 1, "clearance_right": 1, "color": Color.Orange}
        }

    # Create a list of systems using the definitions
    systems = [
        SystemItem(**data["Supply Air"]),
        SystemItem(**data["Return Air"]),
        SystemItem(**data["Sanitary"]),
        SystemItem(**data["Electrical"]),
        SystemItem(**data["Fire Protection"]),
        SystemItem(**data["Exhaust Air"]),
        SystemItem(**data["Storm"])
    ]

    # Convert systems → sizes[(width,height)]
    sizes_row1 = [s.get_size() for s in systems]

    # Pick which systems move to next row
    drop_indices = [0]  # Example: dropping Sanitary, Fire, Storm

    # Set clearance between rows
    row_clearance = 2  # Add this parameter to control vertical spacing between rows

    sizes_row1_kept = [s for i, s in enumerate(sizes_row1) if i not in drop_indices]
    sizes_dropped = [sizes_row1[i] for i in drop_indices]

    # Define the hanger vector (line going up 5 units)
    hanger_vector = rg.Vector3d(0, 500, 0)
    hanger_lines = []

    # First row rectangles
    start_point = rg.Point3d(0, 0, 0)
    row1 = create_rectangle_row(start_point, sizes_row1_kept)
    bbox1, bbox1_curve = bounding_box_as_polyline(row1)
    
    # Create circles and collect colors for first row
    circles_row1 = []
    colors_row1 = []
    x = start_point.X
    y = start_point.Y
    
    for i, system in enumerate(systems):
        if i not in drop_indices:
            center = system.get_circle_center(x, y)
            circle = rg.Circle(center, system.radius)
            circles_row1.append(circle.ToNurbsCurve())
            colors_row1.append(system.color)
            
            width, _ = system.get_size()
            
            # Create hanger line from midpoint of top edge (Row 1 only)
            mid_x = x + width / 2
            mid_y = y
            p_start = rg.Point3d(mid_x, mid_y, 0)
            p_end = p_start + hanger_vector
            hanger_lines.append(rg.Line(p_start, p_end).ToNurbsCurve())

            x += width

    # Second row rectangles with clearance
    start2 = bottom_left_start_point(bbox1, offset=row_clearance)
    row2 = create_rectangle_row(start2, sizes_dropped)
    bbox2, bbox2_curve = bounding_box_as_polyline(row2)
    
    # Create circles and collect colors for second row
    circles_row2 = []
    colors_row2 = []
    x = start2.X
    y = start2.Y
    
    for i in drop_indices:
        system = systems[i]
        center = system.get_circle_center(x, y)
        circle = rg.Circle(center, system.radius)
        circles_row2.append(circle.ToNurbsCurve())
        colors_row2.append(system.color)
        
        width, _ = system.get_size()
        x += width

    # Create dimension bars on the left side
    dimensions = create_dimension_bars(bbox1, bbox2, row_clearance)

    # Return rectangles, bounding boxes, circles, dimensions, and hanger lines
    # (Restored to single list output so geometry is visible in Grasshopper)
    return row1 + [bbox1_curve] + row2 + [bbox2_curve] + circles_row1 + circles_row2 + dimensions + hanger_lines
