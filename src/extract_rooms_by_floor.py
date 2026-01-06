import json
import os

def extract_rooms_by_floor(input_file, floor_name, output_file):
    """
    Extract rooms from a specific floor and convert to ROOMS_DATA format.
    
    Args:
        input_file: Path to rooms_systems.json
        floor_name: Floor to filter (e.g., "קומה 4", "קרקע")
        output_file: Path to output JSON file
    """
    # Read the input JSON
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    rooms_data = []
    
    # Process each room
    for room in data.get('rooms', []):
        # Filter by floor level
        if room.get('level') != floor_name:
            continue
        
        # Get systems - take the first system type if available
        systems = room.get('systems', [])
        if not systems:
            continue  # Skip rooms without systems
        
        # Get the type from the first system
        system_type = systems[0] if isinstance(systems, list) and len(systems) > 0 else ""
        
        # Get points
        points = room.get('points', [])
        if not points:
            continue  # Skip rooms without points
        
        # Create room entry
        room_entry = {
            "room_id": room.get('number', ''),
            "name": room.get('name', ''),
            "mep": {
                "type": system_type
            },
            "points": points
        }
        
        rooms_data.append(room_entry)
    
    # Write output JSON
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(rooms_data, f, ensure_ascii=False, indent=2)
    
    print(f"Extracted {len(rooms_data)} rooms from floor '{floor_name}'")
    print(f"Output saved to: {output_file}")
    
    return rooms_data


if __name__ == "__main__":
    # Configuration
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    
    input_file = os.path.join(project_root, 'data', 'rooms_systems.json')
    output_file = os.path.join(project_root, 'data', 'rooms_data_floor.json')
    
    # Change this to the floor you want to extract
    floor_name = "קומה 4"
    
    # Extract rooms
    rooms_data = extract_rooms_by_floor(input_file, floor_name, output_file)
    
    # Print summary
    print("\nSummary:")
    print(f"Total rooms extracted: {len(rooms_data)}")
    
    # Show sample of first few rooms
    print("\nFirst 3 rooms:")
    for room in rooms_data[:3]:
        print(f"  - {room['name']} ({room['room_id']})")
        print(f"    MEP Type: {room['mep']['type']}")
        print(f"    Points: {len(room['points'])} points")
