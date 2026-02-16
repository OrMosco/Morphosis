"""
Systems JSON Export Module

Exports MEP systems data to JSON format, organized by system type with main lines
and branches. Includes metadata like bend count, line length, branch count, etc.
"""
import logging
import json
import os
import math

logger = logging.getLogger(__name__)

try:
    import Rhino.Geometry as rg
except ImportError:
    rg = None

try:
    import system_definitions
except ImportError:
    system_definitions = None


# Shape and dimension mapping for each MEP system type
SYSTEM_SHAPES_DIMENSIONS = {
    "Drainage HVAC": {
        "shape": "Pipe",
        "dimension": {"radius_cm": 2.0}
    },
    "Drainage": {
        "shape": "Pipe",
        "dimension": {"radius_cm": 5.5}
    },
    "Vent Bath": {
        "shape": "Duct",
        "dimension": {"width_cm": 25.0, "height_cm": 20.0}
    },
    "Vent Kitchens": {
        "shape": "Pipe",
        "dimension": {"radius_cm": 7.5}
    },
    "Sprinklers": {
        "shape": "Pipe",
        "dimension": {"radius_cm": 2.5}
    },
    "Electrical": {
        "shape": "Tray",
        "dimension": {"width_cm": 20.0, "height_cm": 10.0}
    },
    "Communication": {
        "shape": "Duct",
        "dimension": {"width_cm": 10.0, "height_cm": 5.0}
    },
    "Water": {
        "shape": "Pipe",
        "dimension": {"radius_cm": 0.8}
    },
    "Gas": {
        "shape": "Pipe",
        "dimension": {"radius_cm": 0.8}
    }
}


def serialize_point(point):
    """
    Convert Rhino Point3d to [x, y, z] list.
    
    Args:
        point: Rhino Point3d object
    
    Returns:
        List of [x, y, z] coordinates
    """
    if point is None:
        return None
    return [round(point.X, 6), round(point.Y, 6), round(point.Z, 6)]


def serialize_curve(curve, segments=20):
    """
    Convert Rhino NurbsCurve to list of [x, y, z] points.
    
    Args:
        curve: Rhino NurbsCurve object
        segments: Number of segments to divide curve into
    
    Returns:
        List of [x, y, z] coordinate lists
    """
    if curve is None:
        return []
    
    points = []
    
    # Try to use DivideByCount for smooth segmentation
    try:
        params = curve.DivideByCount(segments, True)
        if params:
            for param in params:
                pt = curve.PointAt(param)
                points.append(serialize_point(pt))
            # Add end point
            end_pt = curve.PointAtEnd
            points.append(serialize_point(end_pt))
        else:
            # Fallback to control points
            if hasattr(curve, 'Points'):
                for i in range(curve.Points.Count):
                    pt = curve.Points[i].Location
                    points.append(serialize_point(pt))
    except:
        # Fallback to control points
        if hasattr(curve, 'Points'):
            for i in range(curve.Points.Count):
                pt = curve.Points[i].Location
                points.append(serialize_point(pt))
    
    return points


def count_bends(curve, angle_threshold=10.0):
    """
    Count the number of bends (direction changes) in a curve.
    
    Args:
        curve: Rhino NurbsCurve object
        angle_threshold: Minimum angle change (degrees) to count as a bend
    
    Returns:
        Number of bends detected
    """
    if curve is None:
        return 0
    
    try:
        # Sample points along the curve
        params = curve.DivideByCount(20, True)
        if not params or len(params) < 3:
            return 0
        
        # Get tangent vectors at each point
        tangents = []
        for param in params:
            tangent = curve.TangentAt(param)
            tangents.append(tangent)
        
        # Count significant direction changes
        bend_count = 0
        for i in range(1, len(tangents)):
            prev_tangent = tangents[i - 1]
            curr_tangent = tangents[i]
            
            # Calculate angle between consecutive tangents
            angle_rad = rg.Vector3d.VectorAngle(prev_tangent, curr_tangent)
            angle_deg = math.degrees(angle_rad)
            
            if angle_deg > angle_threshold:
                bend_count += 1
        
        return bend_count
    except:
        return 0


def get_curve_length(curve):
    """
    Get the length of a curve.
    
    Args:
        curve: Rhino NurbsCurve object
    
    Returns:
        Length of the curve (float)
    """
    if curve is None:
        return 0.0
    
    try:
        length = curve.GetLength()
        return round(length, 3)
    except:
        return 0.0


def color_to_rgb(color):
    """
    Convert System.Drawing.Color to RGB list.
    
    Args:
        color: System.Drawing.Color object
    
    Returns:
        List of [R, G, B] values
    """
    if color is None:
        return [128, 128, 128]
    
    try:
        return [color.R, color.G, color.B]
    except:
        return [128, 128, 128]


def export_systems_to_json(systems, output_file):
    """
    Export MEP systems to JSON file, organized by system type.
    
    Args:
        systems: List of SystemItem objects
        output_file: Path to output JSON file
    
    Returns:
        Dictionary with export statistics
    """
    if not systems:
        logger.warning("No systems to export")
        return None
    
    if not system_definitions or not hasattr(system_definitions, 'MEP_SYSTEMS_DATA'):
        logger.warning("ERROR: system_definitions not available")
        return None
    
    # Build output dictionary maintaining system order from MEP_SYSTEMS_DATA
    output = {}
    
    # Create a lookup dictionary for quick access
    systems_by_name = {sys.name: sys for sys in systems if sys.name}
    
    # Statistics
    stats = {
        'total_systems': 0,
        'systems_with_main': 0,
        'systems_with_branches': 0,
        'total_branches': 0,
        'total_main_length': 0.0,
        'total_branch_length': 0.0
    }
    
    # Iterate through all system types in order
    for system_name, system_def in system_definitions.MEP_SYSTEMS_DATA.items():
        stats['total_systems'] += 1
        
        # Get system object if it exists
        system = systems_by_name.get(system_name)
        
        # Get shape and dimension info for this system
        shape_info = SYSTEM_SHAPES_DIMENSIONS.get(system_name, {
            "shape": "Pipe",
            "dimension": {"radius_cm": 0.0}
        })
        
        # Initialize system entry with metadata
        system_entry = {
            "metadata": {
                "radius": system_def.get("radius", 0.0),
                "priority": system_def.get("priority", 50),
                "color": color_to_rgb(system_def.get("color")),
                "clearance_left": system_def.get("clearance_left", 0.0),
                "clearance_right": system_def.get("clearance_right", 0.0),
                "shape": shape_info.get("shape"),
                "dimension": shape_info.get("dimension")
            },
            "main_line": {
                "geometry": [],
                "length": 0.0,
                "bends": 0
            },
            "branches": []
        }
        
        # Process main line if system exists
        if system and system.main_line:
            stats['systems_with_main'] += 1
            main_geometry = serialize_curve(system.main_line)
            main_length = get_curve_length(system.main_line)
            main_bends = count_bends(system.main_line)
            
            system_entry["main_line"] = {
                "geometry": main_geometry,
                "length": main_length,
                "bends": main_bends
            }
            
            stats['total_main_length'] += main_length
        
        # Process branches if system exists
        if system and system.branch_lines:
            stats['systems_with_branches'] += 1
            
            for branch in system.branch_lines:
                branch_geometry = serialize_curve(branch)
                branch_length = get_curve_length(branch)
                branch_bends = count_bends(branch)
                
                branch_entry = {
                    "geometry": branch_geometry,
                    "length": branch_length,
                    "bends": branch_bends
                }
                
                system_entry["branches"].append(branch_entry)
                stats['total_branches'] += 1
                stats['total_branch_length'] += branch_length
        
        # Add system to output
        output[system_name] = system_entry
    
    # Write JSON to file
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        
        logger.info("\n=== SYSTEMS EXPORTED TO JSON ===")
        logger.info("Output file: {}".format(output_file))
        logger.info("\nStatistics:")
        logger.info("  Total systems: {}".format(stats['total_systems']))
        logger.info("  Systems with main lines: {}".format(stats['systems_with_main']))
        logger.info("  Systems with branches: {}".format(stats['systems_with_branches']))
        logger.info("  Total branches: {}".format(stats['total_branches']))
        logger.info("  Total main line length: {:.2f}m".format(stats['total_main_length']))
        logger.info("  Total branch length: {:.2f}m".format(stats['total_branch_length']))
        logger.info("  Total system length: {:.2f}m".format(
            stats['total_main_length'] + stats['total_branch_length']
        ))
        
        return stats
    
    except Exception as e:
        logger.warning("ERROR: Failed to write JSON file: {}".format(str(e)))
        return None


if __name__ == "__main__":
    """
    Standalone execution - can be called from Grasshopper or command line.
    Requires systems to be passed as input.
    """
    logger.info("Systems JSON Export Module")
    logger.info("This module should be called from main.py after systems are created.")
    logger.info("Use: import systems_json; systems_json.export_systems_to_json(systems, 'output.json')")
