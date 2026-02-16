"""
Creates branch lines connecting rooms to MEP systems.
"""
import logging
import Rhino.Geometry as rg

logger = logging.getLogger(__name__)


def create_branch_lines(systems, rooms_centers, room_info):
    """
    Create orthogonal branch lines from room centers to MEP system main lines or existing branches.
    Connects to whichever is closer - creating a tree-like branching structure.
    
    For systems at different Z levels (like row 2), creates vertical drop then horizontal connection.
    
    Args:
        systems: List of SystemItem objects with main_line populated
        rooms_centers: List of lists of Point3d for room centers (each room can have multiple points)
        room_info: List of room dictionaries with MEP type info
    
    Returns:
        List of branch line curves
    """
    branch_lines = []
    
    logger.debug("\n=== BRANCH LINE CREATION DEBUG ===")
    
    for i, room_points in enumerate(rooms_centers):
        if i >= len(room_info):
            continue
            
        mep_type = room_info[i]["mep"].get("type", "")
        
        # Find matching system
        for system in systems:
            if system.name == mep_type and system.main_line:
                # Handle each point in the room
                for room_center in room_points:
                    # Get system's ACTUAL Z level from the main_line
                    system_z = system.main_line.PointAtStart.Z
                    
                    # Keep room center at original Z (don't force it to system Z yet)
                    room_z = room_center.Z
                    
                    # Create a temporary point at system Z for closest point calculation
                    room_center_at_system_z = rg.Point3d(room_center.X, room_center.Y, system_z)
                
                    # Collect all possible connection lines (main line + existing branches)
                    all_lines = [system.main_line] + system.branch_lines
                    
                    # Find the closest point across ALL lines
                    closest_distance = float('inf')
                    closest_point = None
                    closest_line = None
                    
                    for line in all_lines:
                        success, t = line.ClosestPoint(room_center_at_system_z)
                        if success:
                            point_on_line = line.PointAt(t)
                            distance = room_center_at_system_z.DistanceTo(point_on_line)
                            
                            if distance < closest_distance:
                                closest_distance = distance
                                closest_point = point_on_line
                                closest_line = line
                    
                    if closest_point is None:
                        logger.warning("  Room {}: Failed to find closest point".format(i))
                        continue
                    
                    main_point = closest_point
                    is_main_line = (closest_line == system.main_line)
                    connection_type = "MAIN" if is_main_line else "BRANCH"
                    
                    # Check if there's a Z difference
                    tolerance = 0.01
                    has_z_difference = abs(room_z - system_z) > tolerance
                    
                    if has_z_difference:
                        # 3D connection: Room → Down vertically → Horizontal to main line
                        # Point 1: Room center at original Z
                        p1 = room_center
                        
                        # Point 2: Drop straight down to system Z level
                        p2 = rg.Point3d(room_center.X, room_center.Y, system_z)
                        
                        # Point 3: Move horizontally to connection point
                        # Check if we need L-shape in XY plane
                        same_y = abs(p2.Y - main_point.Y) < tolerance
                        same_x = abs(p2.X - main_point.X) < tolerance
                        
                        if same_y or same_x:
                            # Straight horizontal line after vertical drop
                            branch_polyline = rg.Polyline([p1, p2, main_point])
                            logger.debug("  Room {} ({}) -> 3D: VERTICAL DROP + STRAIGHT to {} (dz={:.2f}, dist={:.2f})".format(
                                i, mep_type, connection_type, abs(room_z - system_z), closest_distance))
                        else:
                            # L-shape in XY plane after vertical drop
                            corner = rg.Point3d(main_point.X, p2.Y, system_z)
                            branch_polyline = rg.Polyline([p1, p2, corner, main_point])
                            logger.debug("  Room {} ({}) -> 3D: VERTICAL DROP + L-SHAPE to {} (dz={:.2f}, dist={:.2f})".format(
                                i, mep_type, connection_type, abs(room_z - system_z), closest_distance))
                            logger.debug("    From: ({:.1f}, {:.1f}, {:.1f})".format(p1.X, p1.Y, p1.Z))
                            logger.debug("    Drop to: ({:.1f}, {:.1f}, {:.1f})".format(p2.X, p2.Y, p2.Z))
                            logger.debug("    Corner: ({:.1f}, {:.1f}, {:.1f})".format(corner.X, corner.Y, corner.Z))
                            logger.debug("    To: ({:.1f}, {:.1f}, {:.1f})".format(main_point.X, main_point.Y, main_point.Z))
                        
                        branch_curve = branch_polyline.ToNurbsCurve()
                    else:
                        # 2D connection (same Z): existing logic
                        room_center_adjusted = room_center_at_system_z
                        same_y = abs(room_center_adjusted.Y - main_point.Y) < tolerance
                        same_x = abs(room_center_adjusted.X - main_point.X) < tolerance
                        
                        dx = abs(room_center_adjusted.X - main_point.X)
                        dy = abs(room_center_adjusted.Y - main_point.Y)
                        
                        if same_y or same_x:
                            # Straight line
                            branch_line = rg.Line(room_center_adjusted, main_point)
                            branch_curve = branch_line.ToNurbsCurve()
                            logger.debug("  Room {} ({}) -> 2D: STRAIGHT to {} (dx={:.2f}, dy={:.2f}, dist={:.2f})".format(
                                i, mep_type, connection_type, dx, dy, closest_distance))
                        else:
                            # L-shaped orthogonal polyline - go straight in Y first, then turn in X
                            corner = rg.Point3d(main_point.X, room_center_adjusted.Y, room_center_adjusted.Z)
                            branch_polyline = rg.Polyline([room_center_adjusted, corner, main_point])
                            branch_curve = branch_polyline.ToNurbsCurve()
                            logger.debug("  Room {} ({}) -> 2D: L-SHAPE to {} (dx={:.2f}, dy={:.2f}, dist={:.2f})".format(
                                i, mep_type, connection_type, dx, dy, closest_distance))
                    
                    system.branch_lines.append(branch_curve)
                    branch_lines.append(branch_curve)
                break
    
    logger.info("Total branch lines created: {}".format(len(branch_lines)))
    logger.debug("==================================\n")
    
    return branch_lines
