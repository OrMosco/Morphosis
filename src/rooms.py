import logging
import Rhino.Geometry as rg
import random
import json
import os

logger = logging.getLogger(__name__)

# Room data with MEP type assignments
ROOMS_DATA = [
    
      {
    "room_id": "L04.APT.104.A",
    "name": "‏מטבח 959",
    "systems": [
      {
        "type": "Drainage",
        "point": [
          -6.724884227663766,
          27.108417836411604,
          0.0
        ]
      },
      {
        "type": "Gas",
        "point": [
          -6.524884227663766,
          27.308417836411603,
          0.0
        ]
      },
      {
        "type": "Vent Kitchens",
        "point": [
          -6.124884227663766,
          27.508417836411603,
          0.0
        ]
      },
      {
        "type": "Water",
        "point": [
          -7.924884227663766,
          27.708417836411606,
          0.0
        ]
      }
    ]
  },
  {
    "room_id": "L04.APT.1.A",
    "name": "דירה2 960",
    "systems": [
      {
        "type": "Drainage HVAC",
        "point": [
          -8.183621980164798,
          10.461549854210508,
          0.0
        ]
      },
      {
        "type": "Sprinklers",
        "point": [
          -8.083621980164798,
          10.661549854210508,
          0.0
        ]
      }
    ]
  },
  {
    "room_id": "L04.APT.1.A",
    "name": "‏חדר מגורים 1050",
    "systems": [
      {
        "type": "Drainage HVAC",
        "point": [
          -8.82903371551159,
          31.686107868672867,
          0.0
        ]
      },
      {
        "type": "Sprinklers",
        "point": [
          -8.82903371551159,
          31.886107868672866,
          0.0
        ]
      }
    ]
  },
  {
    "room_id": "L04.APT.103.A",
    "name": "‏חדר רחצה 1 1053",
    "systems": [
      {
        "type": "Vent Bath",
        "point": [
          -10.15586889818384,
          13.529450953449219,
          0.0
        ]
      }
    ]
  },
  {
    "room_id": "L04.V.100.A",
    "name": "אוורור שירותים 1149",
    "systems": [
      {
        "type": "Vent Bath",
        "point": [
          -5.975706883393527,
          21.41663109532932,
          0.0
        ]
      }
    ]
  },
  {
    "room_id": "L04.APT.103.A",
    "name": "‏שירותים 1140",
    "systems": [
      {
        "type": "Vent Bath",
        "point": [
          -9.645106924535675,
          19.673688374806602,
          0.0
        ]
      }
    ]
  },
  {
    "room_id": "L04.APT.103.A",
    "name": "‏חדר רחצה 2 1170",
    "systems": [
      {
        "type": "Vent Bath",
        "point": [
          -10.3439197560394,
          24.296394403183783,
          0.0
        ]
      }
    ]
  },
  {
    "room_id": "L04.APT.103.A",
    "name": "‏חדר רחצה 1 1171",
    "systems": [
      {
        "type": "Vent Bath",
        "point": [
          -12.986377747852558,
          16.77115202778598,
          0.0
        ]
      }
    ]
  },
  {
    "room_id": "L04.APT.103.A",
    "name": "‏ח. רחצה 2 1174",
    "systems": [
      {
        "type": "Vent Bath",
        "point": [
          -4.774127657608533,
          9.47842935222306,
          0.0
        ]
      }
    ]
  },
  {
    "room_id": "L04.V.110.A",
    "name": "‏י. מטבחים 1183",
    "systems": [
      {
        "type": "Vent Kitchens",
        "point": [
          -6.463778738564749,
          21.434660291125756,
          0.0
        ]
      }
    ]
  },
  {
    "room_id": "L04.CA.300.A",
    "name": "אינס+כ.אש 1211",
    "systems": [
      {
        "type": "Drainage HVAC",
        "point": [
          -7.093848448794363,
          18.070762830926373,
          0.0
        ]
      },
      {
        "type": "Drainage",
        "point": [
          -7.093848448794363,
          18.270762830926373,
          0.0
        ]
      },
      {
        "type": "Water",
        "point": [
          -7.093848448794363,
          18.470762830926372,
          0.0
        ]
      }
    ]
  },
  {
    "room_id": "L04.CA.500.A",
    "name": "גז 1213",
    "systems": [
      {
        "type": "Gas",
        "point": [
          -7.123428767176662,
          17.63092690216992,
          0.0
        ]
      }
    ]
  },
  {
    "room_id": "L04.APT.103.A",
    "name": "ח.רחצה 1251",
    "systems": [
      {
        "type": "Vent Bath",
        "point": [
          -6.756662881449267,
          14.607095662794116,
          0.0
        ]
      }
    ]
  },
  {
    "room_id": "L04.APT.101.A",
    "name": "א.ח דירה 1279",
    "systems": [
      {
        "type": "Communication",
        "point": [
          -8.72590891058071,
          24.310418666644683,
          0.0
        ]
      },
      {
        "type": "Electrical",
        "point": [
          -8.92590891058071,
          24.510418666644682,
          0.0
        ]
      }
    ]
  },
  {
    "room_id": "L04.APT.101.A",
    "name": "א.ח דירה 1289",
    "systems": [
      {
        "type": "Communication",
        "point": [
          -7.500466762767689,
          9.98789295922232,
          0.0
        ]
      },
      {
        "type": "Electrical",
        "point": [
          -7.500466762767689,
          10.187892959222319,
          0.0
        ]
      }
    ]
  }
]

def load_rooms_from_json(json_file_path=None):
    """
    Load room data from JSON file.
    
    Args:
        json_file_path: Path to JSON file. If None, uses default path.
    
    Returns:
        List of room dictionaries from JSON
    """
    if json_file_path is None:
        # Default path: assume we're in src folder, go to data folder
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(script_dir)
        json_file_path = os.path.join(project_root, 'data', 'rooms_data_floor.json')
    
    with open(json_file_path, 'r', encoding='utf-8') as f:
        rooms_data = json.load(f)
    
    logger.info("Loaded {} rooms from JSON: {}".format(len(rooms_data), json_file_path))
    return rooms_data


def create_rooms_from_data(rooms_data=None):
    """
    Creates room data from structured room data.
    Groups systems by MEP type across all rooms.
    
    Args:
        rooms_data: List of room dictionaries. If None, loads from JSON.
            {
                "room_id": str,
                "name": str,
                "systems": [
                    {
                        "type": str,
                        "point": [x, y, z]
                    }
                ]
            }
    
    Returns:
        (room_centers, room_info)
        - room_centers: list of lists of room points (grouped by MEP type)
        - room_info: list of dictionaries with room metadata (one per MEP type)
    """
    # Load from JSON if no data provided
    if rooms_data is None:
        rooms_data = load_rooms_from_json()
    
    # Dictionary to group systems by MEP type
    mep_groups = {}
    
    for room_data in rooms_data:
        room_id = room_data.get("room_id", "")
        room_name = room_data.get("name", "")
        systems = room_data.get("systems", [])
        
        for system in systems:
            mep_type = system.get("type", "")
            point_data = system.get("point", [0, 0, 0])
            
            # Initialize group if it doesn't exist
            if mep_type not in mep_groups:
                mep_groups[mep_type] = {
                    "points": [],
                    "room_ids": [],
                    "names": []
                }
            
            # Convert to Rhino point and add to group
            point = rg.Point3d(point_data[0], point_data[1], point_data[2])
            mep_groups[mep_type]["points"].append(point)
            mep_groups[mep_type]["room_ids"].append(room_id)
            mep_groups[mep_type]["names"].append(room_name)
    
    # Convert to output format
    room_centers = []
    room_info = []
    
    for mep_type, group_data in mep_groups.items():
        room_centers.append(group_data["points"])
        
        info = {
            "room_ids": group_data["room_ids"],
            "names": group_data["names"],
            "mep": {"type": mep_type}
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