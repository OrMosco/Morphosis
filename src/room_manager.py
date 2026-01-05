import Rhino.Geometry as rg
import json
import os
from routing_rules import create_json 

def run(target_level, name_filter=None):
    """
    קריאת חדרים וסינון לפי קומה ושם.
    אם name_filter הוא None, יוצגו כל החדרים בקומה.
    """

    data = create_json()["rooms"]
    output_geometry = []
    filtered_rooms = []  # רשימה לשמירת החדרים המסוננים
    
    print(type(data))
    for room in data:
        room_name = room.get("name", "")
        room_level = room.get("level", "")

        # בדיקה 1: האם זו הקומה הנכונה?
        if room_level == target_level:
            
            # בדיקה 2: האם יש פילטר שם? (אם כן, האם השם מופיע בתוך שם החדר?)
            # שימוש ב-.lower() מאפשר חיפוש שלא רגיש לאותיות גדולות/קטנות באנגלית
            if name_filter is None or name_filter in room_name:
                
                # שמירת כל נתוני החדר (כולל systems)
                filtered_rooms.append(room)
                
                # יצירת הגיאומטריה (גבולות)
                boundaries = room.get("boundary", [])
                for loop in boundaries:
                    pts = [rg.Point3d(p[0], p[1], 0.0) for p in loop]  # Force Z=0
                    poly = rg.PolylineCurve(pts)
                    output_geometry.append(poly)
                
                # יצירת נקודת המרכז
                c = room.get("centroid")
                if c:
                    output_geometry.append(rg.Point3d(c[0], c[1], 0.0))  # Force Z=0

    # מיון החדרים לפי number
    filtered_rooms.sort(key=lambda r: r.get('number', ''))
    
    # הדפסת ה-JSON של החדרים המסוננים
    print("\n=== Filtered Rooms JSON ===")
    print(json.dumps(filtered_rooms, indent=2, ensure_ascii=False))
    
    # הדפסת רשימה לפי number
    print("\n=== Rooms By Number ===")
    for room in filtered_rooms:
        room_number = room.get('number', 'N/A')
        room_name = room.get('name', 'N/A')
        print(f"\nNumber: {room_number}")
        print(f"  Name: {room_name}")
        systems = room.get('systems', [])
        if systems:
            print(f"  Systems:")
            for system in systems:
                print(f"    • {system}")
        else:
            print("  Systems: No system")
    
    # הוספת טקסטים למספרי החדרים בריינו
    text_geometry = []
    for room in filtered_rooms:
        room_number = room.get('number', 'N/A')
        room_name = room.get('name', 'N/A')
        systems = room.get('systems', [])
        c = room.get("centroid")
        if c:
            point = rg.Point3d(c[0], c[1], 0.0)  # Force Z=0
            # יצירת טקסט עם מספר, שם ומערכות
            if systems:
                systems_text = "\n".join(systems)
            else:
                systems_text = "No system"
            full_text = f"{room_number}\n{room_name}\n---\n{systems_text}"
            text_dot = rg.TextDot(full_text, point)
            text_geometry.append(text_dot)
    
    return output_geometry + text_geometry
    