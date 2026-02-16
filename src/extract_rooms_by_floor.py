import logging
import json
import os
import re

logger = logging.getLogger(__name__)

# System name mapping from input data to system_definitions.py
SYSTEM_NAME_MAPPING = {
    "bathroom vent": "Vent Bath",
    "kitchen vent": "Vent Kitchens",
    "ac drain": "Drainage HVAC",
    "drainage": "Drainage",
    "water": "Water",
    "gas": "Gas",
    "sprinklers": "Sprinklers",
    "electrical": "Electrical",
    "comms": "Communication"
}

def extract_rooms_by_floor(input_file, floor_name, output_file, x_offset=2.0, y_offset=2.0):
    """
    Extract rooms from a specific floor and convert to ROOMS_DATA format.
    
    Args:
        input_file: Path to rooms_systems.json
        floor_name: Floor to filter (e.g., "קומה 4", "קרקע")
        output_file: Path to output JSON file
        x_offset: Value to add to all X coordinates (default: 0.0)
        y_offset: Value to add to all Y coordinates (default: 0.0)
    """
    # Read the input JSON
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    rooms_data = []
    corridor_center = None
    
    # Process each room
    for room in data.get('rooms', []):
        # Filter by floor level
        if room.get('level') != floor_name:
            continue
        
        # Check if this is the corridor - extract its center point
        room_id = room.get('number', '')
        if '.CC.A' in room_id:  # Matches L01.CC.A, L02.CC.A, etc.
            points = room.get('points', [])
            if points:
                # Get first point as corridor reference
                match = re.search(r'\[([\-\d.,\s]+)\]', points[0])
                if match:
                    coords_str = match.group(1)
                    coords = [float(x.strip()) for x in coords_str.split(',')]
                    corridor_center = [coords[0] + x_offset, coords[1] + y_offset, 0.0]
                    logger.info(f"Found corridor: {room.get('name')} at {corridor_center}")
        
        # Get systems
        systems = room.get('systems', [])
        if not systems:
            continue  # Skip rooms without systems
        
        # Get points
        points = room.get('points', [])
        if not points:
            continue  # Skip rooms without points
        
        # Create systems array with type and point pairs
        systems_array = []
        for i, system_type in enumerate(systems):
            if i < len(points):  # Match each system with a point
                point_str = points[i]
                
                # Extract coordinates from string like "type: [x, y, z]"
                # Find the array part using regex
                match = re.search(r'\[([-\d.,\s]+)\]', point_str)
                if match:
                    coords_str = match.group(1)
                    # Parse the coordinates as floats
                    coords = [float(x.strip()) for x in coords_str.split(',')]
                    # Set Z to 0 and apply offsets to X and Y
                    point_array = [coords[0] + x_offset, coords[1] + y_offset, 0.0]
                else:
                    # If parsing fails, skip this system
                    continue
                
                # Map system name to match system_definitions.py
                mapped_type = SYSTEM_NAME_MAPPING.get(system_type.lower(), system_type)
                
                systems_array.append({
                    "type": mapped_type,
                    "point": point_array
                })
        
        # Create room entry
        room_entry = {
            "room_id": room.get('number', ''),
            "name": room.get('name', ''),
            "systems": systems_array
        }
        
        rooms_data.append(room_entry)
    
    # Separate priority rooms from others
    priority_id = "L01.APT.1.A"
    priority_rooms = [r for r in rooms_data if r['room_id'] == priority_id]
    other_rooms = [r for r in rooms_data if r['room_id'] != priority_id]
    
    # Sort non-priority rooms by distance to corridor
    if corridor_center and other_rooms:
        def distance_to_corridor(room):
            """Calculate minimum distance from room's systems to corridor center"""
            if not room['systems']:
                return float('inf')
            
            min_dist = float('inf')
            for sys in room['systems']:
                point = sys['point']
                # Calculate 2D distance (ignore Z)
                dist = ((point[0] - corridor_center[0])**2 + 
                       (point[1] - corridor_center[1])**2)**0.5
                min_dist = min(min_dist, dist)
            
            return min_dist
        
        # Sort other rooms by distance (closest first)
        other_rooms.sort(key=distance_to_corridor)
        logger.debug(f"\nNon-priority rooms sorted by distance to corridor")
    
    # Combine: priority rooms first, then sorted others
    rooms_data = priority_rooms + other_rooms
    
    # Write output JSON
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(rooms_data, f, ensure_ascii=False, indent=2)
    
    logger.info(f"Extracted {len(rooms_data)} rooms from floor '{floor_name}'")
    logger.info(f"Priority rooms ('{priority_id}'): {len(priority_rooms)}")
    logger.info(f"Other rooms: {len(other_rooms)}")
    logger.info(f"Applied offsets: X={x_offset}, Y={y_offset}")
    logger.info(f"Output saved to: {output_file}")
    
    return rooms_data


if __name__ == "__main__":
    # Configuration
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    
    input_file = os.path.join(project_root, 'data', 'rooms_systems.json')
    output_file = os.path.join(project_root, 'data', 'rooms_data_floor.json')
    
    # Change this to the floor you want to extract
    floor_name = "קומה 3"
    
    # Offset parameters - change these values to shift all points
    x_offset = -0.2
    y_offset = 0.2
    
    # Extract rooms
    rooms_data = extract_rooms_by_floor(input_file, floor_name, output_file, x_offset, y_offset)
    
    # Print summary
    logger.info("\nSummary:")
    logger.info(f"Total rooms extracted: {len(rooms_data)}")
    
    # Show sample of first few rooms
    logger.info("\nFirst 3 rooms:")
    for room in rooms_data[:3]:
        logger.info(f"  - {room['name']} ({room['room_id']})")
        logger.info(f"    Systems: {len(room['systems'])} system(s)")
        for sys in room['systems']:
            logger.debug(f"      - {sys['type']}: {sys['point']}")