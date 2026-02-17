import clr
clr.AddReference("System.Drawing")
from System.Drawing import Color

# Define 7 MEP System Types
# Format: "Name": (radius, clearance_left, clearance_right, Color)
MEP_SYSTEMS_DATA = {
    "Vent Bath": {
        "radius": 0.125, 
        "clearance_left": 0.07, 
        "clearance_right": 0.025, 
        "color": Color.Blue,
        "priority": 30  # Lower = higher priority (largest vent)
    },
    "Vent Kitchens": {
        "radius": 0.075, 
        "clearance_left": 0.00, 
        "clearance_right": 0.07, 
        "color": Color.Magenta,
        "priority": 10
    },
    "Drainage HVAC": {
        "radius": 0.05, 
        "clearance_left": 0.02, 
        "clearance_right": 0.02, 
        "color": Color.Yellow,
        "priority": 10
    },
    "Drainage": {
        "radius": 0.055, 
        "clearance_left": 0.02, 
        "clearance_right": 0.01, 
        "color": Color.Green,
        "priority": 80
    },
    "Water": {
        "radius": 0.02, 
        "clearance_left": 0.005, 
        "clearance_right": 0.01, 
        "color": Color.Purple,
        "priority": 10
    },
    "Gas": {
        "radius": 0.02, 
        "clearance_left": 0.005, 
        "clearance_right": 0.01, 
        "color": Color.Red,
        "priority": 10  # Higher priority due to safety
    },
    "Sprinklers": {
        "radius": 0.03, 
        "clearance_left": 0.01, 
        "clearance_right": 0.01, 
        "color": Color.Orange,
        "priority": 70  # High priority (fire safety)
    },
    "Electrical": {
        "radius": 0.1, 
        "clearance_left": 0.025, 
        "clearance_right": 0.025, 
        "color": Color.Cyan,
        "priority": 80
    },
    "Communication": {
        "radius": 0.2, 
        "clearance_left": 0.1, 
        "clearance_right": 0.025, 
        "color": Color.Brown,
        "priority": 80  # Lowest priority (most flexible)
    }
}
