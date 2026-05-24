# PRD - Dalus MEP Web Viewer

## סקירה כללית

העברת מערכת Dalus MEP (Mechanical, Electrical, Plumbing) מסביבת Rhino/Grasshopper + Python לאפליקציית Web עצמאית מבוססת JavaScript. המערכת תציג בניין עם מערכות MEP, תחשב ניתוב אוטומטי, תזהה התנגשויות ותפתור אותן באמצעות כיפופים (bends).

## מטרות

1. **הפגנת יכולות** - להציג את כל הפונקציונליות של המערכת הקיימת בדפדפן
2. **עצמאות מ-Rhino** - ללא תלות ב-Rhino, Grasshopper, או IronPython
3. **נגישות** - כל משתמש עם דפדפן יכול לראות ולהשתמש במערכת
4. **אינטראקטיביות** - ויזואליזציה תלת-ממדית אינטראקטיבית עם בקרות משתמש

---

## מה המערכת עושה היום (Rhino/Python)

### תהליך העבודה הנוכחי:

1. **טעינת נתוני בניין** - קריאת JSON עם נתוני חדרים, מערכות MEP ונתיבי מסדרון
2. **הגדרת מערכות** - 9 סוגי מערכות MEP (אוורור, ניקוז, מים, גז, ספרינקלרים, חשמל, תקשורת) עם רדיוס, clearance ועדיפות
3. **בניית שורות (Rows)** - סידור המערכות בשורות אופקיות עם מלבנים ועיגולים
4. **יצירת נתיבי מסדרון** - קווים ראשיים (main lines) לאורך המסדרון עבור כל מערכת, בגובה Z שונה לפי הרדיוס
5. **יצירת ענפים (Branches)** - חיבורים אורתוגונליים (L-shape) מנקודות החדרים אל הקו הראשי
6. **זיהוי התנגשויות (Clash Detection)** - בדיקת חפיפה נפחית בין צינורות בתלת-ממד
7. **פתרון בכיפופים (Bends)** - הזזת הצינור בעדיפות נמוכה כדי לעקוף את ההתנגשות
8. **ייצוא JSON** - שמירת כל הגיאומטריה כנקודות סדורות לקובץ JSON

### קבצי נתונים קיימים:

| קובץ | תוכן |
|-------|-------|
| `data/rooms_data_floor.json` | נתוני חדרים - ID, שם, מערכות עם נקודות XYZ |
| `data/user_corridor_path.json` | נקודות ציר המסדרון (polyline) |
| `data/systems_output.json` | פלט מלא - main lines, branches, metadata |
| `data/rooms_systems.json` | מיפוי חדרים למערכות |

---

## ארכיטקטורת הפתרון Web

### Stack טכנולוגי

| רכיב | טכנולוגיה | סיבה |
|-------|-----------|-------|
| שפה | TypeScript | Type safety, IDE support |
| 3D Engine | Three.js | סטנדרט לתלת-ממד בדפדפן, חינמי |
| UI Framework | React | קומפוננטות, state management |
| Build Tool | Vite | מהיר, תמיכה ב-TS ו-React |
| Geometry Math | gl-matrix / מותאם | חישובי וקטורים ומטריצות |
| Centerline | Custom JS | העברת אלגוריתם ה-skeletonization |

### מבנה פרויקט מוצע

```
dalus-web/
├── public/
│   └── data/                    # JSON data files (מהפרויקט הקיים)
├── src/
│   ├── core/                    # לוגיקה חישובית (ללא UI)
│   │   ├── SystemItem.ts        # הגדרת מערכת MEP
│   │   ├── SystemDefinitions.ts # 9 סוגי מערכות עם פרמטרים
│   │   ├── CorridorPath.ts      # יצירת נתיבי מסדרון + offsets
│   │   ├── BranchBuilder.ts     # חיבור חדרים לקו ראשי
│   │   ├── ClashDetector.ts     # זיהוי התנגשויות 3D
│   │   ├── BendResolver.ts      # פתרון כיפופים
│   │   ├── RowBuilder.ts        # סידור שורות
│   │   └── PolygonCenterline.ts # חישוב centerline
│   ├── geometry/                # שכבת גיאומטריה (במקום Rhino.Geometry)
│   │   ├── Point3d.ts           # נקודה תלת-ממדית
│   │   ├── Vector3d.ts          # וקטור
│   │   ├── Polyline.ts          # קו שבור
│   │   ├── BoundingBox.ts       # תיבה תוחמת
│   │   └── GeometryUtils.ts     # פונקציות עזר
│   ├── viewer/                  # שכבת ויזואליזציה (Three.js)
│   │   ├── Scene.ts             # ניהול סצנה
│   │   ├── PipeRenderer.ts      # רינדור צינורות כ-TubeGeometry
│   │   ├── RoomRenderer.ts      # הצגת חדרים
│   │   ├── ClashVisualizer.ts   # הדגשת התנגשויות
│   │   ├── DimensionRenderer.ts # קווי מידה
│   │   └── CameraControls.ts    # בקרות מצלמה
│   ├── ui/                      # React UI
│   │   ├── App.tsx
│   │   ├── Sidebar.tsx          # פאנל בקרה
│   │   ├── SystemPanel.tsx      # הפעלה/כיבוי מערכות
│   │   ├── ClashPanel.tsx       # רשימת התנגשויות
│   │   └── SettingsPanel.tsx    # הגדרות
│   ├── data/                    # טעינת ועיבוד JSON
│   │   ├── DataLoader.ts
│   │   └── types.ts             # TypeScript interfaces
│   └── main.ts
├── package.json
├── tsconfig.json
├── vite.config.ts
└── index.html
```

---

## מודולים - מיפוי Python → JavaScript

### 1. Geometry Layer (במקום `Rhino.Geometry`)

הקוד הנוכחי תלוי ב-`Rhino.Geometry` עבור:
- `Point3d` - נקודות
- `Vector3d` - וקטורים
- `Polyline` - קווים שבורים
- `NurbsCurve` - עקומות
- `BoundingBox` - תיבות תוחמות
- `Line` - קטעים
- `Circle` - מעגלים

**פתרון:** מימוש עצמאי של כל class עם:
- `Point3d` → class עם `X, Y, Z`, מתודות `DistanceTo()`, `Add()`, `Subtract()`
- `Polyline` → class עם מערך נקודות, `ClosestPoint()`, `GetLength()`
- `BoundingBox` → class עם `Min`, `Max`, חישוב מנקודות
- `Line` → class עם `From`, `To`, `ClosestPoint()`

### 2. SystemItem.ts (מתוך `system_item.py` + `main.py`)

```
מחלקה: SystemItem
- radius: number
- clearance_left: number
- clearance_right: number
- color: string (hex)
- name: string
- priority: number
- mainLine: Polyline | null
- branchLines: Polyline[]
- getSize(): [width, height]
```

### 3. CorridorPath.ts (מתוך `corridor_path.py`)

פונקציות:
- `curveFromPoints(points)` → Polyline
- `copyCurveToPoint(curve, target)` → Polyline מועתק לנקודה
- `createOffsetCurves(base, distances)` → Polyline[] בהיסט

**הערה:** ב-Rhino נעשה שימוש ב-`Offset()` של Curve. ב-JS צריך לממש offset ידנית:
- לכל segment, חישוב normal
- הזזה בכיוון ה-normal
- חיבור הנקודות החדשות

### 4. BranchBuilder.ts (מתוך `branch_builder.py`)

לוגיקה:
1. לכל חדר, מצא את המערכת המתאימה לפי סוג MEP
2. חשב `ClosestPoint` על הקו הראשי ועל ענפים קיימים
3. בנה חיבור אורתוגונלי:
   - אם Z שונה: ירידה אנכית → חיבור אופקי (L-shape)
   - אם Z זהה: L-shape ב-XY

### 5. ClashDetector.ts (מתוך `clash_detector.py`)

המודול הכבד ביותר. הלוגיקה:

1. **המרה לסגמנטים** - כל main line וכל branch הופך ל-`PipeSegment` עם radius
2. **בדיקת זוגות** - לכל שני סגמנטים ממערכות שונות:
   - חישוב `ClosestPoints` בין polylines
   - אם `distance < radius_a + radius_b` → CLASH
3. **קיבוץ (Clustering)** - התנגשויות קרובות מקובצות לפי `cluster_distance`
4. **פתרון** - הסגמנט עם עדיפות נמוכה יותר מקבל bend:
   - חישוב כיוון ההרחקה (מעלה/מטה/צדדים)
   - הכנסת נקודות כיפוף לתוך ה-polyline

### 6. PolygonCenterline.ts (מתוך `polygon_centerline.py`)

האלגוריתם הנוכחי משתמש ב-`scikit-image` (skeletonization). באינטרנט:

**אפשרויות:**
- **Option A:** Port של אלגוריתם skeletonization ל-JS (מורכב אבל אפשרי)
- **Option B:** שימוש ב-Voronoi-based medial axis (יותר מתאים ל-JS)
- **Option C:** Straight skeleton algorithm

**המלצה:** Option A עם Canvas API לרסטריזציה + binary image processing ב-JS

---

## ויזואליזציה (Three.js)

### מה מוצג:

1. **צינורות ראשיים** - `TubeGeometry` לאורך ה-main line, בצבע המערכת
2. **ענפים** - `TubeGeometry` דקים יותר מהחדרים לקו הראשי
3. **חדרים** - נקודות או meshes המייצגות חדרים עם labels
4. **מלבני מערכות** - Cross-section view (חתך) להצגת סידור השורות
5. **התנגשויות** - Sphere אדום בנקודות ההתנגשות
6. **כיפופים** - הדגשה ויזואלית של נקודות הכיפוף

### אינטראקציה:

- **OrbitControls** - סיבוב, זום, pan
- **הדלקה/כיבוי מערכות** - toggle לכל מערכת MEP
- **הדגשת התנגשויות** - לחיצה על clash מתקרבת לנקודה
- **אנימציה** - הצגת תהליך הפתרון שלב אחרי שלב
- **מצב צפייה** - 2D (מלמעלה) / 3D (חופשי) / חתך (cross-section)

---

## תהליך פיתוח - שלבים

### שלב 1: תשתית + Geometry Layer
- מימוש `Point3d`, `Vector3d`, `Polyline`, `BoundingBox`, `Line`
- Unit tests לכל class גיאומטרי
- Setup פרויקט: Vite + React + TypeScript + Three.js

### שלב 2: טעינת נתונים + מודל בסיסי
- `DataLoader` - קריאת JSON files (rooms, corridor, systems)
- `SystemDefinitions` - הגדרת 9 מערכות
- `SystemItem` class
- הצגה בסיסית של נקודות בלבד ב-Three.js

### שלב 3: CorridorPath + RowBuilder
- יצירת main lines מנתוני המסדרון
- חישוב offsets בין מערכות
- הצגת הצינורות הראשיים ב-3D
- בניית Cross-section view (שורות מלבנים + עיגולים)

### שלב 4: BranchBuilder
- חיבור חדרים לקווים ראשיים
- L-shape routing
- הצגת ענפים ב-3D

### שלב 5: ClashDetector
- Closest-point algorithm בין polylines
- זיהוי חפיפות נפחיות
- קיבוץ התנגשויות
- הצגת התנגשויות (spheres אדומים)

### שלב 6: Bend Resolution
- לוגיקת כיפופים לפי עדיפות
- עדכון הגיאומטריה לאחר כיפוף
- אנימציית "לפני/אחרי"

### שלב 7: UI + Polish
- Sidebar עם רשימת מערכות (toggle)
- פאנל התנגשויות
- מצבי צפייה (2D/3D/Section)
- Performance optimization

### שלב 8 (אופציונלי): Polygon Centerline
- מימוש skeletonization ב-JS
- שימוש לניתוב אוטומטי בתוך חדרים

---

## מיפוי תלויות

| Python/Rhino | JavaScript Web |
|-------------|----------------|
| `Rhino.Geometry.Point3d` | Custom `Point3d` class |
| `Rhino.Geometry.Polyline` | Custom `Polyline` class |
| `Rhino.Geometry.NurbsCurve` | Custom `Polyline` (מספיק לקווים שבורים) |
| `Rhino.Geometry.BoundingBox` | Custom `BoundingBox` class |
| `Rhino.Geometry.Vector3d` | Custom `Vector3d` / `THREE.Vector3` |
| `Rhino.Geometry.Circle` | `THREE.CircleGeometry` |
| `Rhino.Geometry.Line` | Custom `Line` class |
| `curve.ClosestPoint()` | מימוש ידני - projection על כל segment |
| `curve.Offset()` | מימוש ידני - normal-based offset |
| `curve.DivideByCount()` | interpolation בין נקודות |
| `System.Drawing.Color` | CSS hex / `THREE.Color` |
| `numpy` | Native JS typed arrays |
| `scikit-image` (skeleton) | Custom JS implementation / canvas |
| `scriptcontext` | לא נדרש |
| `importlib.reload()` | לא נדרש (ES modules) |

---

## פורמט נתונים (קלט)

האפליקציה צריכה לקרוא את אותם JSON files שהמערכת הנוכחית מייצרת/צורכת:

### rooms_data_floor.json
```json
[
  {
    "room_id": "L04.APT.104.A",
    "name": "מטבח 959",
    "systems": [
      { "type": "Drainage", "point": [-6.72, 27.10, 0.0] },
      { "type": "Gas", "point": [-6.52, 27.30, 0.0] }
    ]
  }
]
```

### user_corridor_path.json
```json
[
  { "index": 0, "x": -8.597, "y": 15.742, "z": 0.0 },
  { "index": 1, "x": -8.597, "y": 20.998, "z": 0.0 },
  { "index": 2, "x": -5.616, "y": 20.998, "z": 0.0 }
]
```

### system_definitions (hardcoded)
```json
{
  "Vent Bath": { "radius": 0.125, "clearance_left": 0.07, "clearance_right": 0.025, "priority": 30, "color": "#0000FF" },
  "Drainage": { "radius": 0.055, "clearance_left": 0.02, "clearance_right": 0.01, "priority": 80, "color": "#00FF00" }
}
```

---

## קריטריונים להצלחה

1. ✅ האפליקציה רצה בדפדפן ללא שום התקנה (פרט לדפדפן)
2. ✅ מציגה את כל 9 מערכות MEP בתלת-ממד
3. ✅ מחשבת ניתוב (main lines + branches) מנתוני JSON
4. ✅ מזהה ומציגה התנגשויות
5. ✅ פותרת התנגשויות בכיפופים ומציגה את התוצאה
6. ✅ המשתמש יכול להדליק/לכבות מערכות
7. ✅ המשתמש יכול לסובב/לזום את המודל
8. ✅ עובדת עם נתוני JSON בפורמט הקיים

---

## סיכונים ואתגרים

| סיכון | פתרון |
|-------|--------|
| ביצועי Clash Detection עם הרבה סגמנטים | Spatial indexing (octree/BVH), Web Workers |
| דיוק ClosestPoint על polylines | מימוש מדויק segment-by-segment |
| Polygon Centerline ללא scikit-image | Canvas-based rasterization + manual skeleton |
| Offset curves self-intersection | טיפול במקרי קצה (corners חדים) |
| ביצועים עם הרבה geometry | Level-of-detail, instancing, frustum culling |

---

## סיכום

הפרויקט מעביר את כל הלוגיקה של Dalus MEP מ-Rhino/Python ל-JavaScript/TypeScript. התוצאה הסופית היא אפליקציית Web שמקבלת נתוני בניין ב-JSON, מחשבת ניתוב MEP, מזהה התנגשויות, פותרת אותן בכיפופים, ומציגה הכל באופן אינטראקטיבי בתלת-ממד בדפדפן.
