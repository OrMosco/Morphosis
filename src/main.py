"""
Main orchestration module for MEP system visualization.
Coordinates geometry creation, clash detection, and final assembly.
"""
import Rhino.Geometry as rg
import importlib

# Import all modules
try:
    import system_definitions
    importlib.reload(system_definitions)
except ImportError:
    system_definitions = None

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

try:
    import geometry_builder
    importlib.reload(geometry_builder)
except ImportError:
    geometry_builder = None

try:
    import dimension_builder
    importlib.reload(dimension_builder)
except ImportError:
    dimension_builder = None

try:
    import branch_builder
    importlib.reload(branch_builder)
except ImportError:
    branch_builder = None

try:
    import systems_json
    importlib.reload(systems_json)
except ImportError:
    systems_json = None


class SystemItem:
    """
    Represents one MEP system with geometry and properties.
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
        """Returns (width, height) of the rectangle."""
        height = self.radius * 2
        width = height + self.clearance_left + self.clearance_right
        return (width, height)
    
    def get_circle_center(self, rect_start_x, rect_start_y):
        """Returns the center point for the circle within its rectangle."""
        width, height = self.get_size()
        center_x = rect_start_x + width / 2
        center_y = rect_start_y - height / 2
        return rg.Point3d(center_x, center_y, 0)
    
    def get_all_geometry(self):
        """Returns all geometry associated with this system."""
        geom = []
        if self.rectangle:
            geom.append(self.rectangle)
        if self.circle:
            geom.append(self.circle)
        if self.main_line:
            geom.append(self.main_line)
        geom.extend(self.branch_lines)
        return geom


def run():
    """Main execution function - orchestrates all geometry creation."""
    
    # === 1. LOAD SYSTEM DEFINITIONS ===
    systems = _load_systems()
    
    # === 2. LOAD ROOMS ===
    rooms_centers, room_info = _load_rooms()
    
    # === 3. CONFIGURATION ===
    drop_indices = []  # Systems to move to row 2
    row1_order = [0,3,2,4,4,5,7,1]  # Optional: reorder row 1 systems by index (e.g., [2,0,1,3,4] to put 3rd system first)
    row_clearance = 0.2  # Vertical spacing between rows

    # === 4. SEPARATE SYSTEMS INTO ROWS AND APPLY REORDERING ===
    row1_systems = [s for i, s in enumerate(systems) if i not in drop_indices]
    row2_systems = [systems[i] for i in drop_indices]

    # Apply row 1 reordering if specified
    if row1_order:
        row1_systems = [row1_systems[i] for i in row1_order]

    # Get start point from JSON corridor path
    if corridor_path:
        base_corridor = corridor_path.example_curve()
        if base_corridor:
            corridor_start = base_corridor.PointAtStart
            start_point = rg.Point3d(corridor_start.X, corridor_start.Y, 0)
        else:
            start_point = rg.Point3d(0, 0, 0)
    else:
        start_point = rg.Point3d(0, 0, 0)

    # === 5. CREATE ROW 1 GEOMETRY (with reordered systems) ===
    row1, circles_row1, colors_row1, _ = geometry_builder.create_system_row(
        row1_systems, start_point
    )
    bbox1, bbox1_curve = geometry_builder.bounding_box_as_polyline(row1)

    # === 6. CREATE CORRIDOR PATHS FOR ROW 1 ===
    debug_offset_curves = _create_corridor_paths(row1_systems, start_point)
    
    # Calculate max diameter in row 1 for row 2 Z calculation
    max_row1_diameter = max([s.radius * 2 for s in row1_systems]) if row1_systems else 0
    
    # Store Z-translated curves before bending
    z_translated_curves = [s.main_line.DuplicateCurve() for s in row1_systems if s.main_line]
    
    # === 7. CREATE ROW 2 GEOMETRY ===
    start2 = geometry_builder.bottom_left_start_point(bbox1, offset=row_clearance)
    dropped_systems = row2_systems
    
    row2 = []
    circles_row2 = []
    bbox2 = None
    bbox2_curve = None
    
    if dropped_systems:
        row2, circles_row2, _, _ = geometry_builder.create_system_row(
            dropped_systems, start2, []
        )
        bbox2, bbox2_curve = geometry_builder.bounding_box_as_polyline(row2)
        
        # === 7b. CREATE CORRIDOR PATHS FOR ROW 2 ===
        _create_corridor_paths_row2(row2_systems, start_point, start2, 
                                     max_row1_diameter, row_clearance)
    
    # === 8. CREATE DIMENSIONS ===
    dimensions = dimension_builder.create_dimension_bars(bbox1, bbox2, row_clearance)
    
    # === 9. CREATE BRANCH LINES (SEPARATELY FOR EACH ROW) ===
    print("\n=== Creating Branch Lines for Row 1 ===")
    branch_lines_row1 = branch_builder.create_branch_lines(row1_systems, rooms_centers, room_info)
    
    print("\n=== Creating Branch Lines for Row 2 ===")
    branch_lines_row2 = branch_builder.create_branch_lines(row2_systems, rooms_centers, room_info)
    
    branch_lines = branch_lines_row1 + branch_lines_row2
    
    # === 10. RUN CLASH DETECTION ===
    clash_results = _run_clash_detection(systems)
    
    # Extract pipe geometry and bend points from clash results
    pipe_geometry = []
    bend_points = []
    if clash_results and 'debug_geometry' in clash_results:
        pipe_geometry = clash_results['debug_geometry'].get('pipe_geometry', [])
        if pipe_geometry:
            print("\nExtracted {} pipe surfaces for visualization".format(len(pipe_geometry)))
        
        bend_points = clash_results['debug_geometry'].get('bend_points', [])
        if bend_points:
            print("Extracted {} bend control points for visualization".format(len(bend_points)))
    
    # === 11. REBUILD GEOMETRY AFTER BENDS ===
    main_lines = [s.main_line for s in systems if s.main_line]
    branch_lines = [bl for s in systems for bl in s.branch_lines]
    
    # === 12. CREATE COPY AT (0,0,0) ===
    copy_geom = _create_copy_at_origin(row1, circles_row1, row2, circles_row2, 
                                        bbox1_curve, bbox2_curve, start_point)
    
    # === 13. RETURN ALL GEOMETRY ===
    result = row1 + circles_row1
    if bbox1_curve:
        result.append(bbox1_curve)
    result.extend(row2 + circles_row2)
    if bbox2_curve:
        result.append(bbox2_curve)
    
    # Flatten rooms_centers (list of lists) to display all points
    all_room_points = []
    for points_group in rooms_centers:
        all_room_points.extend(points_group)
    
    result.extend(dimensions + main_lines + all_room_points + branch_lines)
    
    # Add the copy geometry
    result.extend(copy_geom)

    # Add pipe geometry for visualization
    if pipe_geometry:
        result.extend(pipe_geometry)
        print("\nAdded {} pipe surfaces to Rhino output".format(len(pipe_geometry)))
    
    # === 14. ORGANIZE LINES BY SYSTEM TYPE ===
    organized = None
    if clash_detector:
        organized = clash_detector.get_lines_by_system_type(systems)
        clash_detector.print_lines_by_system_type(systems)
    
    # === 15. EXPORT SYSTEMS TO JSON ===
    if systems_json:
        import os
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(script_dir)
        output_file = os.path.join(project_root, 'data', 'systems_output.json')
        systems_json.export_systems_to_json(systems, output_file)
    
    """"
    # Add debug offset curves (before Z translation)
    if debug_offset_curves:
        result.extend(debug_offset_curves)
        print("\nAdded {} offset curves (before Z translation) for debugging".format(len(debug_offset_curves)))
    
    # Add Z-translated curves (before bending)
    if z_translated_curves:
        result.extend(z_translated_curves)
        print("Added {} Z-translated curves (before bending) for debugging".format(len(z_translated_curves)))
    
    # Add bend control points for debugging
    if bend_points:
        result.extend(bend_points)
        print("Added {} bend control points for debugging".format(len(bend_points)))
    """
    return result, organized

def _create_copy_at_origin(row1, circles_row1, row2, circles_row2, bbox1_curve, bbox2_curve, original_start):
    """Create a copy of all row geometry translated to start at (0,0,0)."""
    copy_geom = []
    
    # Calculate translation vector from original start point to origin
    translation = rg.Vector3d(-original_start.X, -original_start.Y, -original_start.Z)
    
    # Copy and translate row 1
    for geom in row1 + circles_row1:
        if geom:
            copied = geom.Duplicate()
            copied.Translate(translation)
            copy_geom.append(copied)
    
    # Copy and translate bbox1
    if bbox1_curve:
        copied = bbox1_curve.Duplicate()
        copied.Translate(translation)
        copy_geom.append(copied)
    
    # Copy and translate row 2
    for geom in row2 + circles_row2:
        if geom:
            copied = geom.Duplicate()
            copied.Translate(translation)
            copy_geom.append(copied)
    
    # Copy and translate bbox2
    if bbox2_curve:
        copied = bbox2_curve.Duplicate()
        copied.Translate(translation)
        copy_geom.append(copied)
    
    print("\nCreated {} copied geometries at origin".format(len(copy_geom)))
    
    return copy_geom

def _load_systems():
    """Load system definitions and create SystemItem objects."""
    if system_definitions:
        data = system_definitions.MEP_SYSTEMS_DATA
    else:
        # Fallback data
        import clr
        clr.AddReference("System.Drawing")
        from System.Drawing import Color
        data = {
            "Vent Bath": {"radius": 11, "clearance_left": 5, "clearance_right": 2, "color": Color.Blue, "priority": 10},
            "Vent Kitchens": {"radius": 6, "clearance_left": 2, "clearance_right": 2, "color": Color.Magenta, "priority": 20},
            "Drainage HVAC": {"radius": 5, "clearance_left": 2, "clearance_right": 2, "color": Color.Yellow, "priority": 30},
            "Drainage": {"radius": 4, "clearance_left": 1, "clearance_right": 1, "color": Color.Green, "priority": 40},
            "Water": {"radius": 4, "clearance_left": 1, "clearance_right": 1, "color": Color.Purple, "priority": 50},
            "Gas": {"radius": 2, "clearance_left": 7, "clearance_right": 1, "color": Color.Red, "priority": 60},
            "Sprinklers": {"radius": 8, "clearance_left": 1, "clearance_right": 1, "color": Color.Orange, "priority": 10},
            "Electrical": {"radius": 3, "clearance_left": 1, "clearance_right": 1, "color": Color.Cyan, "priority": 70},
            "Communication": {"radius": 2, "clearance_left": 1, "clearance_right": 1, "color": Color.Brown, "priority": 80}
        }
    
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
            priority=system_data.get("priority", 50)
        ))
    
    return systems


def _load_rooms():
    """Load room geometry and data."""
    if rooms:
        return rooms.create_rooms_from_data()
    return [], []


def _create_corridor_paths(systems, start_point):
    """Generate corridor paths for given systems (becomes their main_line)."""
    if not corridor_path or not systems:
        return []
    
    base_corridor = corridor_path.example_curve()
    offset_distances = []
    x = start_point.X
    first_mid_x = None
    debug_offset_curves = []  # For debugging
    
    for i, system in enumerate(systems):  # Process all provided systems
        width, _ = system.get_size()
        mid_x = x + width / 2
        
        if i == 0:
            # First system - copy to its midpoint and lower to Z = -radius
            first_mid_x = mid_x
            target_pt = rg.Point3d(mid_x, start_point.Y, -system.radius)
            corridor_curve = corridor_path.copy_curve_to_point(base_corridor, target_pt)
            system.main_line = corridor_curve
        else:
            # Calculate offset distance from first system
            offset_dist = mid_x - first_mid_x
            offset_distances.append(offset_dist)
        
        x += width
    
    # Create offset curves for systems 2-9
    if offset_distances and systems[0].main_line:
        offset_curves = corridor_path.create_offset_curves(systems[0].main_line, offset_distances)
        debug_offset_curves = offset_curves[:]  # Store for debugging
        
        # Lower each offset curve to its system's Z = -radius and set as main line
        for i, curve in enumerate(offset_curves):
            system = systems[i + 1]
            z_diff = -system.radius - (-systems[0].radius)
            if abs(z_diff) > 0.001:
                curve.Translate(rg.Vector3d(0, 0, z_diff))
            system.main_line = curve
    
    return debug_offset_curves


def _create_corridor_paths_row2(systems, row1_start_point, row2_start_point, 
                                 max_row1_diameter, row_clearance):
    """Generate corridor paths for row 2 systems.
    
    Row 2 curves use the same base corridor as row 1, offset horizontally,
    and positioned at: Z = -(max_row1_diameter + row_clearance + system.radius)
    
    Args:
        systems: List of row 2 SystemItem objects
        row1_start_point: Starting point of row 1 (for Y reference)
        row2_start_point: Starting point of row 2 (for X positions)
        max_row1_diameter: Maximum diameter in row 1
        row_clearance: Vertical clearance between rows
    """
    if not corridor_path or not systems:
        return
    
    base_corridor = corridor_path.example_curve()
    if not base_corridor:
        return
    
    # Calculate offset distances and create curves
    offset_distances = []
    x = row2_start_point.X
    row2_first_mid_x = None
    
    for i, system in enumerate(systems):
        width, _ = system.get_size()
        mid_x = x + width / 2
        
        # Calculate Z depth for this system
        z_depth = -(max_row1_diameter + row_clearance + system.radius)
        
        if i == 0:
            # First row 2 system - copy corridor to its position
            target_pt = rg.Point3d(mid_x, row1_start_point.Y, z_depth)
            corridor_curve = corridor_path.copy_curve_to_point(base_corridor, target_pt)
            system.main_line = corridor_curve
            row2_first_mid_x = mid_x
        else:
            # Calculate offset distance from first row 2 system
            offset_dist = mid_x - row2_first_mid_x
            offset_distances.append(offset_dist)
        
        x += width
    
    # Create offset curves for remaining row 2 systems
    if offset_distances and systems[0].main_line:
        offset_curves = corridor_path.create_offset_curves(systems[0].main_line, offset_distances)
        
        # Adjust Z depth for each offset curve based on its system's radius
        for i, curve in enumerate(offset_curves):
            system = systems[i + 1]
            z_depth = -(max_row1_diameter + row_clearance + system.radius)
            
            # Calculate Z difference from first row 2 system
            first_z = -(max_row1_diameter + row_clearance + systems[0].radius)
            z_diff = z_depth - first_z
            
            if abs(z_diff) > 0.001:
                curve.Translate(rg.Vector3d(0, 0, z_diff))
            
            system.main_line = curve
    
    print("\nRow 2: Created corridor paths for {} systems".format(len(systems)))
    print("  Z depth range: {:.2f} to {:.2f}".format(
        -(max_row1_diameter + row_clearance + max([s.radius for s in systems])),
        -(max_row1_diameter + row_clearance + min([s.radius for s in systems]))
    ))


def _run_clash_detection(systems):
    """Execute clash detection and apply bends."""
    if not clash_detector:
        return None
    
    config = {
        'cluster_distance': 2.0,
        'overlap_threshold': 0.5,
        'safety_margin': 1.0,
        'sample_distance': 5.0,
        'generate_pipes': True,
    }
    
    clash_results = clash_detector.detect_clashes(systems, config)
    
    # Print debug info
    if clash_results:
        print("\n=== CLASH DETECTION RESULTS ===")
        print("Total clashes: {}".format(clash_results['debug_data']['clashes_detected']))
        if 'bends_applied' in clash_results['debug_data']:
            print("Bends applied: {}".format(clash_results['debug_data']['bends_applied']))
    
    return clash_results
