"""
Creates branch lines connecting rooms to MEP systems.
"""
import Rhino.Geometry as rg


def create_branch_lines(systems, rooms_centers, room_info):
    """
    Create orthogonal branch lines from room centers to MEP system main lines.
    
    Args:
        systems: List of SystemItem objects with main_line populated
        rooms_centers: List of lists of Point3d for room centers (each room can have multiple points)
        room_info: List of room dictionaries with MEP type info
    
    Returns:
        List of branch line curves
    """
    branch_lines = []
    
    print("\n=== BRANCH LINE CREATION DEBUG ===")
    
    for i, room_points in enumerate(rooms_centers):
        if i >= len(room_info):
            continue
            
        mep_type = room_info[i]["mep"].get("type", "")
        
        # Find matching system
        for system in systems:
            if system.name == mep_type and system.main_line:
                # Handle each point in the room
                for room_center in room_points:
                    # Adjust room center to system Z level
                    z_value = -system.radius
                    room_center_adjusted = rg.Point3d(room_center.X, room_center.Y, z_value)
                
                    # Find closest point on main line
                    success, t = system.main_line.ClosestPoint(room_center_adjusted)
                    if not success:
                        print("  Room {}: Failed to find closest point".format(i))
                        continue
                    
                    main_point = system.main_line.PointAt(t)
                    
                    # Check if straight line is possible
                    tolerance = 0.01
                    same_y = abs(room_center_adjusted.Y - main_point.Y) < tolerance
                    same_x = abs(room_center_adjusted.X - main_point.X) < tolerance
                    
                    # Calculate differences for debug
                    dx = abs(room_center_adjusted.X - main_point.X)
                    dy = abs(room_center_adjusted.Y - main_point.Y)
                    
                    if same_y or same_x:
                        # Straight line
                        branch_line = rg.Line(room_center_adjusted, main_point)
                        branch_curve = branch_line.ToNurbsCurve()
                        print("  Room {} ({}) -> STRAIGHT line (dx={:.2f}, dy={:.2f})".format(i, mep_type, dx, dy))
                    else:
                        # L-shaped orthogonal polyline - go straight in Y first, then turn in X
                        corner = rg.Point3d(main_point.X, room_center_adjusted.Y, room_center_adjusted.Z)
                        branch_polyline = rg.Polyline([room_center_adjusted, corner, main_point])
                        branch_curve = branch_polyline.ToNurbsCurve()
                        print("  Room {} ({}) -> L-SHAPE (dx={:.2f}, dy={:.2f})".format(i, mep_type, dx, dy))
                        print("    From: ({:.1f}, {:.1f}, {:.1f})".format(room_center_adjusted.X, room_center_adjusted.Y, room_center_adjusted.Z))
                        print("    Corner: ({:.1f}, {:.1f}, {:.1f})".format(corner.X, corner.Y, corner.Z))
                        print("    To: ({:.1f}, {:.1f}, {:.1f})".format(main_point.X, main_point.Y, main_point.Z))
                    
                    system.branch_lines.append(branch_curve)
                    branch_lines.append(branch_curve)
                break
    
    print("Total branch lines created: {}".format(len(branch_lines)))
    print("==================================\n")
    
    return branch_lines
