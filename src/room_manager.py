import Rhino.Geometry as rg
import json
import os

def run(target_level, name_filter=None):
    """
    קריאת חדרים וסינון לפי קומה ושם.
    אם name_filter הוא None, יוצגו כל החדרים בקומה.
    """
    json_path = r"C:\Users\Or\Documents\dalus\data\rooms_data.json"
    
    if not os.path.exists(json_path):
        return "קובץ ה-JSON לא נמצא"

    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        return str(e)

    rooms = data.get("rooms", [])
    output_geometry = []

    for room in rooms:
        room_name = room.get("name", "")
        room_level = room.get("level", "")

        # בדיקה 1: האם זו הקומה הנכונה?
        if room_level == target_level:
            
            # בדיקה 2: האם יש פילטר שם? (אם כן, האם השם מופיע בתוך שם החדר?)
            # שימוש ב-.lower() מאפשר חיפוש שלא רגיש לאותיות גדולות/קטנות באנגלית
            if name_filter is None or name_filter in room_name:
                
                # יצירת הגיאומטריה (גבולות)
                boundaries = room.get("boundary", [])
                for loop in boundaries:
                    pts = [rg.Point3d(p[0], p[1], p[2]) for p in loop]
                    poly = rg.PolylineCurve(pts)
                    output_geometry.append(poly)
                
                # יצירת נקודת המרכז
                c = room.get("centroid")
                if c:
                    output_geometry.append(rg.Point3d(c[0], c[1], c[2]))

    return output_geometry