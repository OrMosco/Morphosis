import clr
clr.AddReference("System.Drawing")
from System.Drawing import Color

# Define 7 MEP System Types
# Format: "Name": (radius, clearance_left, clearance_right, Color)
MEP_SYSTEMS_DATA = {
    "Vent Bath": {
        "radius": 10, 
        "clearance_left": 20, 
        "clearance_right": 20, 
        "color": Color.Blue,
        "priority": 10  # Lower = higher priority (largest vent)
    },
    "Vent Kitchens": {
        "radius": 10, 
        "clearance_left": 10, 
        "clearance_right": 10, 
        "color": Color.Magenta,
        "priority": 20
    },
    "Drainage HVAC": {
        "radius": 5, 
        "clearance_left": 15, 
        "clearance_right": 10, 
        "color": Color.Yellow,
        "priority": 30
    },
    "Drainage": {
        "radius": 6, 
        "clearance_left": 20, 
        "clearance_right": 10, 
        "color": Color.Green,
        "priority": 40
    },
    "Water": {
        "radius": 4, 
        "clearance_left": 1, 
        "clearance_right": 1, 
        "color": Color.Purple,
        "priority": 50
    },
    "Gas": {
        "radius": 2, 
        "clearance_left": 7, 
        "clearance_right": 1, 
        "color": Color.Red,
        "priority": 60  # Higher priority due to safety
    },
    "Sprinklers": {
        "radius": 3, 
        "clearance_left": 1, 
        "clearance_right": 1, 
        "color": Color.Orange,
        "priority": 10  # High priority (fire safety)
    },
    "Electrical": {
        "radius": 5, 
        "clearance_left": 20, 
        "clearance_right": 20, 
        "color": Color.Cyan,
        "priority": 70
    },
    "Communication": {
        "radius": 10, 
        "clearance_left": 1, 
        "clearance_right": 1, 
        "color": Color.Brown,
        "priority": 80  # Lowest priority (most flexible)
    }
}
