"""
Room resolution and rule-based assignment for MEP systems and points.

This module:
- Loads room data from a JSON export
- Groups rooms by floor
- Applies ordered fallback rules to resolve which MEP systems and points
  belong to each room
- Mutates the room entries in-place with resolved outputs

Terminology:
- Room chain: ordered list of fallback room identifiers
- Effective room: first room in the chain that exists on the floor
- Rules are applied transitively (rules that fall back INTO a room apply)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Set


JSON_FILE_PATH = Path(r"C:\Users\Or\Documents\dalus\data\rooms_data_c.json")

# Connection point offset configuration
OFFSET_DISTANCE = 15.0  # cm between connection points
OFFSET_DIRECTION = "X"  # "X" or "Y" axis for offset


def load_input(path: Path) -> Dict[str, Any]:
    """
    Load the input JSON file.

    Args:
        path: Path to the JSON file.

    Returns:
        Parsed JSON content as a dictionary.
    """
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def extract_floors(rooms_raw: List[Dict[str, Any]]) -> Set[str]:
    """
    Extract unique floor identifiers from room numbers.

    Floors are derived from the prefix before the first dot
    and filtered to basement and level floors only (B*, L*).

    Args:
        rooms_raw: Raw room objects from input.

    Returns:
        Set of floor identifiers.
    """
    floors: Set[str] = set()
    for r in rooms_raw:
        number = r.get("number", "")
        if not number:
            continue
        floor = number.split(".", 1)[0]
        if floor.startswith(("B", "L")):
            floors.add(floor)
    return floors


def build_floor_index(
    rooms_raw: List[Dict[str, Any]],
    floors: Set[str],
) -> Dict[str, Dict[str, Any]]:
    """
    Group rooms by floor and derive available room identifiers.

    Args:
        rooms_raw: Raw room objects from input.
        floors: Set of floor identifiers.

    Returns:
        Mapping of floor -> metadata:
            - rooms_raw: all rooms on that floor
            - available_rooms: room identifiers present on the floor
            - count: number of rooms
    """
    floors_index: Dict[str, Dict[str, Any]] = {}

    for floor in sorted(floors):
        rooms_in_floor = [r for r in rooms_raw if r.get("number", "").startswith(floor)]
        available_rooms = {
            ".".join(r["number"].split(".")[1:3])
            for r in rooms_in_floor
            if r.get("number", "").startswith(("L", "B"))
        }

        floors_index[floor] = {
            "rooms_raw": rooms_in_floor,
            "available_rooms": available_rooms,
            "count": len(rooms_in_floor),
        }

    return floors_index


SYSTEMS_MASTER: List[Dict[str, Any]] = [
    {"room": ["APT.1"], "systems": ["ac drain", "sprinklers"]},
    {"room": ["APT.101", "APT.102", "APT.1"], "systems": ["electrical"]},
    {"room": ["APT.102", "APT.101", "APT.1"], "systems": ["comms"]},
    {"room": ["APT.103"], "systems": ["bathroom vent"]},
    {"room": ["APT.104", "APT.103", "APT.106", "APT.107", "APT.1"], "systems": ["water", "drainage"]},
    {"room": ["APT.104", "APT.106"], "systems": ["gas"]},
    {"room": ["APT.104"], "systems": ["kitchen vent"]},
    {"room": ["CA.400", "CA.300", "CA.310"], "systems": ["ac drain"]},
    {"room": ["CA.400", "CA.310"], "systems": ["sprinklers"]},
    {"room": ["CA.300", "CA.310"], "systems": ["water", "drainage"]},
    {"room": ["CA.500"], "systems": ["gas"]},
    {
        "room": ["CA.100", "CA.110", "CA.120", "CA.130", "CA.140", "CA.150", "CA.151", "CA.152"],
        "systems": ["electrical"],
    },
    {
        "room": ["CA.200", "CA.100", "CA.110", "CA.120", "CA.130", "CA.140", "CA.150", "CA.151", "CA.152"],
        "systems": ["comms"],
    },
    {"room": ["V.100", "V.110"], "systems": ["bathroom vent"]},
    {"room": ["V.110", "V.100"], "systems": ["kitchen vent"]},
]


POINTS_MASTER: List[Dict[str, Any]] = [
    {
        "room": ["CA.300"],
        "points": ["pump 1 (vertical only)", "pump 2 (vertical only)", "drainage", "water", "sprinklers"],
    },
    {
        "room": ["CA.400"],
        "points": ["ac drain", "water", "pressure pipe 1 (vertical only)", "pressure pipe 2 (vertical only)"],
    },
    {"room": ["CA.600"], "points": ["garbage shoot 1 (vertical only)", "garbage shoot 2 (vertical only)"]},
]


def build_rules(
    systems_master: List[Dict[str, Any]],
    points_master: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Normalize systems and points definitions into a unified rule list.

    Args:
        systems_master: System routing rules.
        points_master: Point routing rules.

    Returns:
        Unified rule list with explicit systems and points keys.
    """
    rules: List[Dict[str, Any]] = []

    for r in systems_master:
        rules.append({"room": r["room"], "systems": r["systems"], "points": []})

    for r in points_master:
        rules.append({"room": r["room"], "systems": [], "points": r["points"]})

    return rules


def resolve_room(
    target_room: str,
    available_rooms: Set[str],
    rules: List[Dict[str, Any]],
) -> Dict[str, List[str]]:
    """
    Resolve systems and points that effectively terminate in a room.

    A rule applies if its fallback chain resolves to the target room,
    given the rooms available on the floor.

    Args:
        target_room: Room identifier being resolved (e.g. 'APT.1').
        available_rooms: Rooms that physically exist on the floor.
        rules: Unified rule set.

    Returns:
        Dictionary with resolved 'systems' and 'points'.
    """
    systems: List[str] = []
    points: List[str] = []

    for rule in rules:
        chain = rule.get("room") or []
        if not chain:
            continue

        effective = next((r for r in chain if r in available_rooms), None)
        if effective == target_room:
            systems.extend(rule.get("systems") or [])
            points.extend(rule.get("points") or [])

    return {
        "systems": sorted(set(systems)),
        "points": sorted(set(points)),
    }


def calculate_connection_points(
    centroid: List[float],
    systems: List[str],
) -> List[Dict[str, Any]]:
    """
    Calculate offset connection points for a room based on its systems.
    
    Points are arranged in a linear row centered on the centroid.
    For odd number of systems: middle point is at centroid.
    For even number: points are symmetric around centroid.
    
    Args:
        centroid: [x, y, z] coordinates of room center.
        systems: List of system names for this room.
    
    Returns:
        List of connection point dictionaries with x, y, z, and system.
    """
    if not systems or not centroid:
        return []
    
    connection_points = []
    num_systems = len(systems)
    
    # Calculate offset index for each system (centered around 0)
    for i, system in enumerate(systems):
        offset_index = i - (num_systems - 1) / 2.0
        offset_value = offset_index * OFFSET_DISTANCE
        
        # Apply offset based on direction
        if OFFSET_DIRECTION == "X":
            x = centroid[0] + offset_value
            y = centroid[1]
        else:  # Y direction
            x = centroid[0]
            y = centroid[1] + offset_value
        
        connection_points.append({
            "x": x,
            "y": y,
            "z": 0.0,  # Always at Z=0
            "system": system
        })
        
        print(f"  System '{system}': offset={offset_value:.1f}cm -> ({x:.1f}, {y:.1f}, 0.0)")
    
    return connection_points


def room_key_from_number(number: str) -> str:
    """
    Extract room key from a full room number.

    Example:
        'L01.APT.104.A' -> 'APT.104'

    Args:
        number: Full room number string.

    Returns:
        Normalized room key.
    """
    parts = number.split(".")
    return ".".join(parts[1:3]) if len(parts) >= 3 else ""


def create_json() -> None:
    """
    Entry point.

    Loads data, builds floor indexes, resolves systems and points,
    and updates room objects in-place.
    """
    data = load_input(JSON_FILE_PATH)
    rooms_raw = data.get("rooms", [])

    floors = extract_floors(rooms_raw)
    floors_index = build_floor_index(rooms_raw, floors)

    rules_master = build_rules(SYSTEMS_MASTER, POINTS_MASTER)

    for floor_data in floors_index.values():
        available_rooms = floor_data["available_rooms"]
        for room in floor_data["rooms_raw"]:
            key = room_key_from_number(room.get("number", ""))
            if not key:
                continue
            
            # Resolve systems and points
            resolved = resolve_room(key, available_rooms, rules_master)
            room.update(resolved)
            
            # Calculate connection points based on systems
            centroid = room.get("centroid")
            systems = resolved.get("systems", [])
            if centroid and systems:
                connection_pts = calculate_connection_points(centroid, systems)
                room["connection_points"] = connection_pts
                # Verify it was added
                if "connection_points" in room:
                    print(f"DEBUG [routing_rules]: Room {room.get('number', 'N/A')} -> ADDED {len(connection_pts)} connection points for systems: {systems}")
                else:
                    print(f"DEBUG [routing_rules]: Room {room.get('number', 'N/A')} -> FAILED to add connection_points!")
            else:
                room["connection_points"] = []
                if not systems:
                    print(f"DEBUG [routing_rules]: Room {room.get('number', 'N/A')} has NO SYSTEMS")

    print(f"\nDEBUG [routing_rules]: Returning data with {len(data.get('rooms', []))} rooms")
    return data

def main():
    data = create_json()
    # For demonstration purposes, we print the first room's data
    if data and "rooms" in data and len(data["rooms"]) > 0:
        print(json.dumps(data["rooms"][0], indent=2))

if __name__ == "__main__":
    main()

