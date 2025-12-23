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
try:
    import rooms
    importlib.reload(rooms)
except ImportError:
    rooms = None

try:
    import clash_detector
    importlib.reload(clash_detector)
except ImportError:
    clash_detector = None

try:
    import corridor_path
    importlib.reload(corridor_path)
except ImportError:
    corridor_path = None

class SystemItem:
    """
    Represents one MEP system slice, defined by:
    - radius of the circle (controls height)
    - clearance left/right (controls width)
    - color (for visualization)
    - priority (for clash resolution - lower = higher priority)
    - geometry (rectangle, circle, main_line, branch_lines)
    """

    def __init__(self, radius, clearance_left, clearance_right, color=None, name=None, priority=50):
        self.radius = radius
        self.clearance_left = clearance_left
        self.clearance_right = clearance_right
        self.color = color
        self.name = name
        self.priority = priority
        
        # Geometry components
        self.rectangle = None
        self.circle = None
        self.main_line = None
        self.branch_lines = []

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
    
    def get_all_geometry(self):
        """
        Returns all geometry associated with this system
        """
        geom = []
        if self.rectangle:
            geom.append(self.rectangle)
        if self.circle:
            geom.append(self.circle)
        if self.main_line:
            geom.append(self.main_line)
        geom.extend(self.branch_lines)
        return geom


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
            "Vent Bath": {"radius": 11, "clearance_left": 5, "clearance_right": 2, "color": Color.Blue},
            "Vent Kitchens": {"radius": 6, "clearance_left": 2, "clearance_right": 2, "color": Color.Magenta},
            "Drainage HVAC": {"radius": 5, "clearance_left": 2, "clearance_right": 2, "color": Color.Yellow},
            "Drainage": {"radius": 4, "clearance_left": 1, "clearance_right": 1, "color": Color.Green},
            "Water": {"radius": 4, "clearance_left": 1, "clearance_right": 1, "color": Color.Purple},
            "Gas": {"radius": 2, "clearance_left": 7, "clearance_right": 1, "color": Color.Red},
            "Sprinklers": {"radius": 8, "clearance_left": 1, "clearance_right": 1, "color": Color.Orange},
            "Electrical": {"radius": 3, "clearance_left": 1, "clearance_right": 1, "color": Color.Cyan},
            "Communication": {"radius": 2, "clearance_left": 1, "clearance_right": 1, "color": Color.Brown}
        }

    # Create a list of systems using the definitions
    system_names = ["Vent Bath", "Vent Kitchens", "Drainage HVAC", "Drainage", 
                    "Water", "Gas", "Sprinklers", "Electrical", "Communication"]
    
    systems = []
    for name in system_names:
        system_data = data[name]
        systems.append(SystemItem(
            radius=system_data["radius"],
            clearance_left=system_data["clearance_left"],
            clearance_right=system_data["clearance_right"],
            color=system_data["color"],
            name=name,
            priority=system_data.get("priority", 50)  # Default mid-priority if not specified
        ))

    # Convert systems → sizes[(width,height)]
    sizes_row1 = [s.get_size() for s in systems]

    # Pick which systems move to next row
    drop_indices = []  # Example: dropping Sanitary, Fire, Storm

    # Set clearance between rows
    row_clearance = 2  # Add this parameter to control vertical spacing between rows

    sizes_row1_kept = [s for i, s in enumerate(sizes_row1) if i not in drop_indices]
    sizes_dropped = [sizes_row1[i] for i in drop_indices]

    # Generate the room curves
    rooms_curves = []
    rooms_centers = []
    room_info = []
    if rooms:
        rooms_curves, rooms_centers, room_info = rooms.create_rooms_from_data(rooms.ROOMS_DATA)

    # First row rectangles
    start_point = rg.Point3d(0, 0, 0)
    x = start_point.X
    y = start_point.Y
    
    row1 = []
    circles_row1 = []
    colors_row1 = []
    
    for i, system in enumerate(systems):
        if i not in drop_indices:
            width, height = system.get_size()
            
            # Create rectangle
            p0 = rg.Point3d(x, y, 0)
            p1 = rg.Point3d(x + width, y, 0)
            p2 = rg.Point3d(x + width, y - height, 0)
            p3 = rg.Point3d(x, y - height, 0)
            poly = rg.Polyline([p0, p1, p2, p3, p0])
            system.rectangle = poly.ToNurbsCurve()
            row1.append(system.rectangle)
            
            # Create circle
            center = system.get_circle_center(x, y)
            circle = rg.Circle(center, system.radius)
            system.circle = circle.ToNurbsCurve()
            circles_row1.append(system.circle)
            colors_row1.append(system.color)
            
            # Main line will be set by corridor path below

            x += width
    
    bbox1, bbox1_curve = bounding_box_as_polyline(row1)

    # Generate corridor path curves for all 9 systems
    corridor_curves = []
    if corridor_path and systems:
        base_corridor = corridor_path.example_curve()
        
        # Calculate offset distances for each system
        offset_distances = []
        x = start_point.X
        first_mid_x = None
        
        for i, system in enumerate(systems[:9]):  # All 9 systems
            width, _ = system.get_size()
            mid_x = x + width / 2
            
            if i == 0:
                # First system - copy to its midpoint and lower to Z = -radius
                first_mid_x = mid_x
                target_pt = rg.Point3d(mid_x, start_point.Y, -system.radius)
                corridor_curve = corridor_path.copy_curve_to_point(base_corridor, target_pt)
                system.main_line = corridor_curve  # SET AS MAIN LINE
                corridor_curves.append(corridor_curve)
            else:
                # Calculate offset distance from first system
                offset_dist = mid_x - first_mid_x
                offset_distances.append(offset_dist)
            
            x += width
        
        # Create offset curves for systems 2-9
        if corridor_curves and offset_distances:
            offset_curves = corridor_path.create_offset_curves(corridor_curves[0], offset_distances)
            corridor_curves.extend(offset_curves)
            
            # Lower each offset curve to its system's Z = -radius and SET AS MAIN LINE
            for i, curve in enumerate(offset_curves):
                system = systems[i + 1]  # offset_curves[0] corresponds to systems[1]
                z_diff = -system.radius - (-systems[0].radius)
                if abs(z_diff) > 0.001:
                    curve.Translate(rg.Vector3d(0, 0, z_diff))
                system.main_line = curve  # SET AS MAIN LINE
                corridor_curves.append(curve)

    # Second row rectangles with clearance
    start2 = bottom_left_start_point(bbox1, offset=row_clearance)
    x = start2.X
    y = start2.Y
    
    row2 = []
    circles_row2 = []
    colors_row2 = []
    
    for i in drop_indices:
        system = systems[i]
        width, height = system.get_size()
        
        # Create rectangle
        p0 = rg.Point3d(x, y, 0)
        p1 = rg.Point3d(x + width, y, 0)
        p2 = rg.Point3d(x + width, y - height, 0)
        p3 = rg.Point3d(x, y - height, 0)
        poly = rg.Polyline([p0, p1, p2, p3, p0])
        system.rectangle = poly.ToNurbsCurve()
        row2.append(system.rectangle)
        
        # Create circle
        center = system.get_circle_center(x, y)
        circle = rg.Circle(center, system.radius)
        system.circle = circle.ToNurbsCurve()
        circles_row2.append(system.circle)
        colors_row2.append(system.color)
        
        x += width
    
    bbox2, bbox2_curve = bounding_box_as_polyline(row2)

    # Create dimension bars on the left side
    dimensions = create_dimension_bars(bbox1, bbox2, row_clearance)

    # Create branch lines from room centers to closest points on hanger lines
    branch_lines = []
    if rooms and room_info:
        for i, room_center in enumerate(rooms_centers):
            # Get the MEP type for this room
            mep_type = room_info[i]["mep"].get("type", "")
            
            # Find the system that matches this MEP type
            for system in systems:
                if system.name == mep_type and system.main_line:
                    # Get the hanger line curve
                    hanger_curve = system.main_line
                    
                    # Set room center at the same z value as the MEP system (negative radius)
                    z_value = -system.radius
                    room_center_adjusted = rg.Point3d(room_center.X, room_center.Y, z_value)
                    
                    # Find closest point on the hanger line
                    success, t = hanger_curve.ClosestPoint(room_center_adjusted)
                    if success:
                        closest_pt = hanger_curve.PointAt(t)
                        
                        # Create branch line from adjusted room center to closest point
                        branch_line = rg.Line(room_center_adjusted, closest_pt).ToNurbsCurve()
                        system.branch_lines.append(branch_line)
                        branch_lines.append(branch_line)
                    break

    # === CLASH DETECTION ===
    clash_results = None
    clash_points = []
    cluster_centers = []
    bend_previews = []
    pipe_geometry = []
    
    if clash_detector:
        print("\n=== RUNNING CLASH DETECTION ===")
        
        config = {
            'cluster_distance': 2000.0,
            'overlap_threshold': 50.0,
            'safety_margin': 100.0,
            'sample_distance': 500.0,
            'generate_pipes': True  # Enable 3D pipe geometry visualization
        }
        
        clash_results = clash_detector.detect_clashes(systems, config)
        
        # Print detailed results
        print("\n=== CLASH DETECTION RESULTS ===")
        print("Total segments: {}".format(clash_results['debug_data']['total_segments']))
        print("  Main lines: {}".format(clash_results['debug_data']['segments_by_role'].get('main', 0)))
        print("  Branch lines: {}".format(clash_results['debug_data']['segments_by_role'].get('branch', 0)))
        print("\nTotal clashes: {}".format(clash_results['debug_data']['clashes_detected']))
        
        if clash_results['debug_data']['clashes_by_segment']:
            print("\nClashes per segment:")
            for seg_id, count in clash_results['debug_data']['clashes_by_segment'].items():
                print("  {}: {} clashes".format(seg_id, count))
        
        print("\nTotal clusters: {}".format(clash_results['debug_data']['clusters_formed']))
        
        if clash_results['debug_data']['clusters_by_segment']:
            print("\nClusters per segment:")
            for seg_id, count in clash_results['debug_data']['clusters_by_segment'].items():
                print("  {}: {} clusters".format(seg_id, count))
        
        print("\nBend decisions: {} clusters require bends".format(clash_results['debug_data']['bends_required']))
        
        if clash_results['debug_data']['bend_reasons']:
            print("\nBend reasons:")
            for seg_id, reasons in clash_results['debug_data']['bend_reasons'].items():
                print("  Segment {}:".format(seg_id))
                for reason in reasons:
                    print("    - {}".format(reason))
        
        print("\nBend geometry generation:")
        print("  Bends applied: {}".format(clash_results['debug_data']['bends_applied']))
        print("  Bends failed: {}".format(clash_results['debug_data']['bends_failed']))
        
        clash_points = clash_results['debug_geometry']['clash_points']
        cluster_centers = clash_results['debug_geometry']['cluster_centers']
        bend_previews = clash_results['debug_geometry']['bend_previews']
        pipe_geometry = clash_results['debug_geometry']['pipe_geometry']
        print("\nVisualization geometry:")
        print("  Clash points: {}".format(len(clash_points)))
        print("  Cluster centers: {}".format(len(cluster_centers)))
        print("  Bend preview curves: {}".format(len(bend_previews)))
        if pipe_geometry:
            print("  3D Pipe surfaces: {}".format(len(pipe_geometry)))
        print("=================================\n")
        
        # Rebuild branch_lines from systems to get updated bent geometry
        branch_lines = []
        for system in systems:
            branch_lines.extend(system.branch_lines)
        
        # Rebuild main_lines (corridor paths) from systems to get updated bent geometry
        main_lines = []
        for system in systems:
            if system.main_line:
                main_lines.append(system.main_line)

    # Return all geometry (main_lines are now corridor paths with potential bends)
    return row1 + [bbox1_curve] + row2 + [bbox2_curve] + circles_row1 + circles_row2 + dimensions + main_lines + rooms_curves + rooms_centers + branch_lines
