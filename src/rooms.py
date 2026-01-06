import Rhino.Geometry as rg
import random

# Room data with MEP type assignments
ROOMS_DATA = [
    {
        "room_id": "ROOM_001",
        "name": "Bathroom 1",
        "mep": {
            "type": "Vent Bath",
            "radius": 11,
            "clearance_left": 5,
            "clearance_right": 2,
            "color": "blue"
        },
        "points": [[2.0, 0.5, 0.0]]  # Changed to 'points' array
    },
    {
        "room_id": "ROOM_002",
        "name": "Kitchen",
        "mep": {
            "type": "Vent Kitchens",
            "radius": 6,
            "clearance_left": 2,
            "clearance_right": 2,
            "color": "magenta"
        },
        "points": [[8.0, 1.5, 0.0], [8.5, 6.0, 0.0]]  # Example with multiple points
    },
    {
        "room_id": "ROOM_003",
        "name": "Utility Room",
        "mep": {
            "type": "Drainage HVAC",
            "radius": 4,
            "clearance_left": 1,
            "clearance_right": 1,
            "color": "green"
        },
        "points": [[6.64, 1.835, 0.0]]
    },
    {
        "room_id": "ROOM_004",
        "name": "Bathroom 2",
        "mep": {
            "type": "Drainage",
            "radius": 11,
            "clearance_left": 5,
            "clearance_right": 2,
            "color": "blue"
        },
        "points": [[2.73, 10.825, 0.0]]
    },
    {
        "room_id": "ROOM_005",
        "name": "Mechanical Room",
        "mep": {
            "type": "Water",
            "radius": 8,
            "clearance_left": 1,
            "clearance_right": 1,
            "color": "orange"
        },
        "points": [[3.86, 7.6, 0.0]]
    },
    {
        "room_id": "ROOM_006",
        "name": "Office",
        "mep": {
            "type": "Gas",
            "radius": 3,
            "clearance_left": 1,
            "clearance_right": 1,
            "color": "cyan"
        },
        "points": [[11.56, 7.0, 0.0]]
    },
    {
        "room_id": "ROOM_007",
        "name": "Conference Room",
        "mep": {
            "type": "Sprinklers",
            "radius": 10,
            "clearance_left": 3,
            "clearance_right": 3,
            "color": "red"
        },
        "points": [[9.0, 5.0, 0.0]]
    },
    {
        "room_id": "ROOM_008",
        "name": "Lobby",
        "mep": {
            "type": "Electrical",
            "radius": 5,
            "clearance_left": 2,
            "clearance_right": 2,
            "color": "yellow"
        },
        "points": [[6.0, 0.3, 0.0]]
    },
    {
        "room_id": "ROOM_009",
        "name": "Server Room",
        "mep": {
            "type": "Sprinklers",
            "radius": 7,
            "clearance_left": 2,
            "clearance_right": 2,
            "color": "purple"
        },
        "points": [[17.0, 3.0, 0.0]]
    },

]

def create_rooms_from_data(rooms_data):
    """
    Creates room data from structured room data.
    Groups rooms with the same MEP type together.
    
    Args:
        rooms_data: List of room dictionaries with structure:
            {
                "room_id": str,
                "name": str,
                "mep": {
                    "type": str,
                    "radius": float,
                    "clearance_left": float,
                    "clearance_right": float,
                    "color": str
                },
                "points": [[x, y, z], ...]  # Changed to support multiple points
            }
    
    Returns:
        (room_centers, room_info)
        - room_centers: list of lists of room points (grouped by MEP type)
        - room_info: list of dictionaries with room metadata (one per MEP type)
    """
    # Dictionary to group rooms by MEP type
    mep_groups = {}
    
    for room_data in rooms_data:
        mep_type = room_data.get("mep", {}).get("type", "")
        
        # Initialize group if it doesn't exist
        if mep_type not in mep_groups:
            mep_groups[mep_type] = {
                "points": [],
                "room_ids": [],
                "names": [],
                "mep": room_data.get("mep", {})
            }
        
        # Extract points array
        points_data = room_data.get("points", [[0, 0, 0]])
        
        # Convert to Rhino points and add to group
        for point_data in points_data:
            point = rg.Point3d(point_data[0], point_data[1], point_data[2])
            mep_groups[mep_type]["points"].append(point)
        
        mep_groups[mep_type]["room_ids"].append(room_data.get("room_id", ""))
        mep_groups[mep_type]["names"].append(room_data.get("name", ""))
    
    # Convert to output format
    room_centers = []
    room_info = []
    
    for mep_type, group_data in mep_groups.items():
        room_centers.append(group_data["points"])
        
        info = {
            "room_ids": group_data["room_ids"],
            "names": group_data["names"],
            "mep": group_data["mep"]
        }
        room_info.append(info)
    
    return room_centers, room_info

def create_random_rooms(count=6):
    """
    Creates random closed polygon rectangles (rooms) floating in the space above.
    Returns (room_curves, room_centers)
    """
    room_curves = []
    room_centers = []
    random.seed(1) # Keep geometry stable between runs
    
    for _ in range(count):
        # Random position (somewhat above the systems)
        x = random.uniform(120, 200)
        y = random.uniform(50, 300)
        z = 0
        
        # Random size
        width = random.uniform(10, 20)
        height = random.uniform(10, 30)
        
        p0 = rg.Point3d(x, y, z)
        p1 = rg.Point3d(x + width, y, z)
        p2 = rg.Point3d(x + width, y + height, z)
        p3 = rg.Point3d(x, y + height, z)
        
        poly = rg.Polyline([p0, p1, p2, p3, p0])
        curve = poly.ToNurbsCurve()
        room_curves.append(curve)

        # Calculate center
        amp = rg.AreaMassProperties.Compute(curve)
        if amp:
            room_centers.append(amp.Centroid)
        
    return room_curves, room_centers