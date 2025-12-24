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
        "polygon": [
            { "x": -190.0, "y": 150.0, "z": 0.0 },
            { "x": -196.0, "y": 150.0, "z": 0.0 },
            { "x": -196.0, "y": 155.0, "z": 0.0 },
            { "x": -190.0, "y": 155.0, "z": 0.0 }
        ]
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
        "polygon": [
            { "x": 373.0, "y": 360.0, "z": 0.0 },
            { "x": 375.0, "y": 360.0, "z": 0.0 },
            { "x": 375.0, "y": 370.0, "z": 0.0 },
            { "x": 373.0, "y": 370.0, "z": 0.0 }
        ]
    },
    {
        "room_id": "ROOM_003",
        "name": "Utility Room",
        "mep": {
            "type": "Drainage",
            "radius": 4,
            "clearance_left": 1,
            "clearance_right": 1,
            "color": "green"
        },
        "polygon": [
            { "x": 360.0, "y": 185.0, "z": 0.0 },
            { "x": 368.0, "y": 185.0, "z": 0.0 },
            { "x": 368.0, "y": 182.0, "z": 0.0 },
            { "x": 360.0, "y": 182.0, "z": 0.0 }
        ]
    },
    {
        "room_id": "ROOM_004",
        "name": "Bathroom 2",
        "mep": {
            "type": "Vent Bath",
            "radius": 11,
            "clearance_left": 5,
            "clearance_right": 2,
            "color": "blue"
        },
        "polygon": [
            { "x": -375.0, "y": 1580.0, "z": 0.0 },
            { "x": -371.0, "y": 1580.0, "z": 0.0 },
            { "x": -371.0, "y": 1585.0, "z": 0.0 },
            { "x": -375.0, "y": 1585.0, "z": 0.0 }
        ]
    },
    {
        "room_id": "ROOM_005",
        "name": "Mechanical Room",
        "mep": {
            "type": "Sprinklers",
            "radius": 8,
            "clearance_left": 1,
            "clearance_right": 1,
            "color": "orange"
        },
        "polygon": [
            { "x": 380.0, "y": 70.0, "z": 0.0 },
            { "x": 392.0, "y": 70.0, "z": 0.0 },
            { "x": 392.0, "y": 82.0, "z": 0.0 },
            { "x": 380.0, "y": 82.0, "z": 0.0 }
        ]
    },
    {
        "room_id": "ROOM_006",
        "name": "Office",
        "mep": {
            "type": "Electrical",
            "radius": 3,
            "clearance_left": 1,
            "clearance_right": 1,
            "color": "cyan"
        },
        "polygon": [
            { "x": 350.0, "y": -95.0, "z": 0.0 },
            { "x": 362.0, "y": -95.0, "z": 0.0 },
            { "x": 362.0, "y": -105.0, "z": 0.0 },
            { "x": 350.0, "y": -105.0, "z": 0.0 }
        ]
    }
]

def create_rooms_from_data(rooms_data):
    """
    Creates room curves from structured room data.
    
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
                "polygon": [{"x": float, "y": float, "z": float}, ...]
            }
    
    Returns:
        (room_curves, room_centers, room_info)
        - room_curves: list of Rhino curve objects
        - room_centers: list of centroid points
        - room_info: list of dictionaries with room metadata
    """
    room_curves = []
    room_centers = []
    room_info = []
    
    for room_data in rooms_data:
        # Extract polygon points
        polygon_data = room_data.get("polygon", [])
        if len(polygon_data) < 3:
            continue
            
        # Convert to Rhino points
        points = [rg.Point3d(pt["x"], pt["y"], pt["z"]) for pt in polygon_data]
        
        # Close the polygon if not already closed
        if points[0] != points[-1]:
            points.append(points[0])
        
        # Create polyline and convert to curve
        poly = rg.Polyline(points)
        curve = poly.ToNurbsCurve()
        room_curves.append(curve)
        
        # Calculate center
        amp = rg.AreaMassProperties.Compute(curve)
        if amp:
            room_centers.append(amp.Centroid)
        else:
            room_centers.append(points[0])
        
        # Store room metadata
        info = {
            "room_id": room_data.get("room_id", ""),
            "name": room_data.get("name", ""),
            "mep": room_data.get("mep", {})
        }
        room_info.append(info)
    
    return room_curves, room_centers, room_info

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