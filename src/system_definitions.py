import clr
clr.AddReference("System.Drawing")
from System.Drawing import Color

# Define 7 MEP System Types
# Format: "Name": (radius, clearance_left, clearance_right, Color)
MEP_SYSTEMS_DATA = {
    "Vent Bath": {
        "radius": 0.1, 
        "clearance_left": 0.15, 
        "clearance_right": 0.15, 
        "color": Color.Blue,
        "priority": 10  # Lower = higher priority (largest vent)
    },
    "Vent Kitchens": {
        "radius": 0.1, 
        "clearance_left": 0.15, 
        "clearance_right": 0.15, 
        "color": Color.Magenta,
        "priority": 20
    },
    "Drainage HVAC": {
        "radius": 0.05, 
        "clearance_left": 0.05, 
        "clearance_right": 0.05, 
        "color": Color.Yellow,
        "priority": 30
    },
    "Drainage": {
        "radius": 0.06, 
        "clearance_left": 0.02, 
        "clearance_right": 0.01, 
        "color": Color.Green,
        "priority": 40
    },
    "Water": {
        "radius": 0.04, 
        "clearance_left": 0.01, 
        "clearance_right": 0.01, 
        "color": Color.Purple,
        "priority": 50
    },
    "Gas": {
        "radius": 0.02, 
        "clearance_left": 0.07, 
        "clearance_right": 0.01, 
        "color": Color.Red,
        "priority": 60  # Higher priority due to safety
    },
    "Sprinklers": {
        "radius": 0.03, 
        "clearance_left": 0.01, 
        "clearance_right": 0.01, 
        "color": Color.Orange,
        "priority": 10  # High priority (fire safety)
    },
    "Electrical": {
        "radius": 0.1, 
        "clearance_left": 0.1, 
        "clearance_right": 0.1, 
        "color": Color.Cyan,
        "priority": 70
    },
    "Communication": {
        "radius": 0.1, 
        "clearance_left": 0.1, 
        "clearance_right": 0.1, 
        "color": Color.Brown,
        "priority": 80  # Lowest priority (most flexible)
    }
}
