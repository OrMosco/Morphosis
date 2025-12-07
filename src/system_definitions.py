import clr
clr.AddReference("System.Drawing")
from System.Drawing import Color

# Define 7 MEP System Types
# Format: "Name": (radius, clearance_left, clearance_right, Color)
MEP_SYSTEMS_DATA = {
    "Supply Air": {
        "radius": 11, 
        "clearance_left": 2, 
        "clearance_right": 2, 
        "color": Color.Blue
    },
    "Return Air": {
        "radius": 6, 
        "clearance_left": 2, 
        "clearance_right": 2, 
        "color": Color.Magenta
    },
    "Exhaust Air": {
        "radius": 5, 
        "clearance_left": 2, 
        "clearance_right": 2, 
        "color": Color.Yellow
    },
    "Sanitary": {
        "radius": 4, 
        "clearance_left": 1, 
        "clearance_right": 1, 
        "color": Color.Green
    },
    "Storm": {
        "radius": 4, 
        "clearance_left": 1, 
        "clearance_right": 1, 
        "color": Color.Purple
    },
    "Fire Protection": {
        "radius": 2, 
        "clearance_left": 7, 
        "clearance_right": 1, 
        "color": Color.Red
    },
    "Electrical": {
        "radius": 8, 
        "clearance_left": 1, 
        "clearance_right": 1, 
        "color": Color.Orange
    }
}
