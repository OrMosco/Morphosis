# Web-Based MEP System Migration Plan
## From Rhino/Grasshopper to Web Application

**Project**: Morphosis (Dalus) - MEP Clash Detection & Layout System  
**Date**: February 2026  
**Version**: 1.0

---

## Executive Summary

This document outlines a comprehensive plan to migrate the existing Rhino/Grasshopper-based MEP (Mechanical, Electrical, Plumbing) system layout and clash detection tool to a modern web-based application. The current system relies on Rhino 7+ with Grasshopper and Python scripting, which limits accessibility and collaboration. The web-based solution will provide:

- **Browser-based 3D visualization** using Three.js
- **Platform independence** - runs on any device with a web browser
- **Real-time collaboration** capabilities
- **Cloud-based processing** and data storage
- **Modern UI/UX** with interactive controls
- **No Rhino/Grasshopper dependencies**

---

## 1. Current System Architecture Analysis

### 1.1 Core Components

The existing system consists of several interconnected Python modules that work within the Rhino/Grasshopper environment:

#### **A. System Definitions (`system_definitions.py`)**
- Defines 9 MEP system types: Vent Bath, Vent Kitchens, Drainage HVAC, Drainage, Water, Gas, Sprinklers, Electrical, Communication
- Each system has:
  - Radius (pipe diameter)
  - Clearance zones (left/right)
  - Color coding
  - Priority levels (for clash resolution)
  - System-specific parameters

#### **B. Room Management (`rooms.py`, `routing_rules.py`)**
- Loads room data from JSON files (extracted from BIM/Revit models)
- Contains room geometry (boundaries, centroids)
- Rule-based system assignment to rooms
- Fallback logic for multi-room coordination
- Oriented Bounding Box (OBB) calculation for room centers

#### **C. Geometry Generation (`geometry_builder.py`, `row_builder.py`)**
- Creates visual representations of MEP systems
- Arranges systems in horizontal rows
- Generates bounding boxes
- Creates circles representing pipe cross-sections
- Handles multi-row layouts with vertical separation

#### **D. Corridor Path Management (`corridor_path.py`)**
- Defines the main routing path for MEP systems
- Loads path from JSON file (`user_corridor_path.json`)
- Generates offset curves for parallel system routing
- Handles curve copying and translation
- Z-axis positioning based on system priorities

#### **E. Branch Connection System (`branch_builder.py`)**
- Creates connections from main lines to individual rooms
- Generates orthogonal branch lines (L-shaped or T-shaped)
- Handles 3D routing with vertical drops
- Tree-like branching structure (branches can connect to other branches)
- Distance-based connection optimization

#### **F. Clash Detection Engine (`clash_detector.py`)**
- 3D collision detection between pipe segments
- Main line ↔ Branch line clash detection
- Branch ↔ Branch clash detection
- Uses pipe radius for volumetric collision
- Computes overlap depth
- Clusters nearby clashes
- Priority-based resolution (lower priority systems bend away)
- Automatic bend generation with control points
- Pipe surface generation for visualization

#### **G. Polygon Centerline Algorithm (`polygon_centerline.py`)**
- Morphological skeletonization using scikit-image
- Extracts medial axis of polygons
- Used for optimal corridor routing
- Configurable resolution for accuracy
- Handles complex room shapes

#### **H. Main Orchestrator (`main.py`)**
- Coordinates all modules
- Manages execution flow:
  1. Load system definitions
  2. Load room data
  3. Create geometry for multiple rows
  4. Generate corridor paths
  5. Create branch connections
  6. Run clash detection
  7. Apply automatic bends
  8. Generate final 3D geometry
  9. Export to JSON
- Handles data import/export

### 1.2 Current Data Flow

```
[Revit/BIM Model]
      ↓
[JSON Export] (rooms_data.json)
      ↓
[Python Processing in Grasshopper]
      ↓
[System Layout + Clash Detection]
      ↓
[3D Geometry in Rhino]
      ↓
[Visual Review + Manual Adjustments]
```

### 1.3 Key Dependencies

**Runtime Environment:**
- Rhino 7+ (3D modeling platform)
- Grasshopper (visual programming environment)
- Python 3.x (embedded in Rhino)

**Python Libraries:**
- `Rhino.Geometry` (3D geometry operations - proprietary)
- `numpy` (numerical operations)
- `scikit-image` (image processing for skeletonization)
- `scipy` (scientific computing)
- `matplotlib` (polygon rasterization)

### 1.4 Current Limitations

1. **Platform Lock-in**: Requires expensive Rhino license
2. **Single User**: No concurrent collaboration
3. **Desktop Only**: Cannot run on mobile or tablets
4. **Manual Workflow**: Requires Grasshopper knowledge
5. **Limited Automation**: Needs manual trigger in Grasshopper
6. **No Version Control**: Difficult to track design iterations
7. **Data Silos**: Results trapped in Rhino format
8. **Scalability**: Processing limited to single machine

---

## 2. Proposed Web Architecture

### 2.1 Technology Stack

#### **Frontend**

**Core Framework:**
- **React 18+** with TypeScript
  - Component-based architecture
  - Strong typing for reliability
  - Large ecosystem and community

**3D Visualization:**
- **Three.js r150+** for 3D rendering
  - WebGL-based high-performance rendering
  - Extensive geometry and material support
  - Active community and documentation
- **@react-three/fiber** - React renderer for Three.js
  - Declarative 3D scene management
  - React hooks integration
  - Better state management
- **@react-three/drei** - Useful helpers and abstractions
  - OrbitControls for camera manipulation
  - Gizmos and debug tools
  - Pre-built components

**UI Components:**
- **Material-UI (MUI) v5** or **Ant Design**
  - Professional component library
  - Accessibility built-in
  - Customizable theming
- **React DnD** - Drag and drop for system arrangement
- **Zustand** or **Redux Toolkit** - State management

**Additional Libraries:**
- **d3.js** - For 2D diagrams and data visualization
- **turf.js** - Geospatial operations (polygon analysis)
- **earcut** - Polygon triangulation
- **potpack** - Rectangle packing algorithms

#### **Backend**

**API Server:**
- **Node.js 18+ with Express** or **Fastify**
  - JavaScript/TypeScript consistency with frontend
  - Large ecosystem
- **Python 3.10+ with FastAPI** (Alternative)
  - If keeping existing Python algorithms
  - Automatic API documentation
  - Async support

**Computation Engine:**
- **Python 3.10+** - Port existing algorithms
  - Keep proven clash detection logic
  - Maintain polygon centerline algorithm
  - Scientific computing libraries (NumPy, SciPy)

**Database:**
- **PostgreSQL 15+** with PostGIS
  - Spatial data support
  - JSONB for flexible schemas
  - Reliable and performant
- **MongoDB** (Alternative)
  - Document-based for flexible room data
  - Good for JSON-heavy workflows

**File Storage:**
- **AWS S3** or **MinIO** (self-hosted S3-compatible)
  - BIM file uploads
  - Geometry caching
  - Export results

**Queue System:**
- **BullMQ** with Redis
  - Background job processing
  - Clash detection jobs
  - Export generation

#### **DevOps & Infrastructure**

- **Docker** - Containerization
- **Kubernetes** or **Docker Compose** - Orchestration
- **GitHub Actions** - CI/CD
- **Nginx** - Reverse proxy and static file serving
- **Let's Encrypt** - SSL certificates

### 2.2 System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        WEB BROWSER                          │
│  ┌────────────────────────────────────────────────────┐    │
│  │            React Application (TypeScript)           │    │
│  │                                                      │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────┐ │    │
│  │  │   Three.js   │  │  UI Controls │  │ Data Mgr │ │    │
│  │  │  3D Viewer   │  │   (MUI/Ant)  │  │(Zustand) │ │    │
│  │  └──────────────┘  └──────────────┘  └──────────┘ │    │
│  │                                                      │    │
│  │  ┌──────────────────────────────────────────────┐  │    │
│  │  │         WebGL Rendering Pipeline              │  │    │
│  │  │  (Geometry, Materials, Lights, Cameras)      │  │    │
│  │  └──────────────────────────────────────────────┘  │    │
│  └────────────────────────────────────────────────────┘    │
└──────────────────────┬──────────────────────────────────────┘
                       │ REST API / WebSocket
                       ↓
┌─────────────────────────────────────────────────────────────┐
│                     API GATEWAY (Node.js/Express)           │
│  ┌────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │    Auth    │  │  File Upload │  │  WebSocket   │       │
│  │   Service  │  │   Handler    │  │   Server     │       │
│  └────────────┘  └──────────────┘  └──────────────┘       │
└──────────────────┬──────────────────────────────────────────┘
                   │
         ┌─────────┴──────────┬──────────────┐
         ↓                    ↓              ↓
┌──────────────────┐  ┌─────────────────┐  ┌──────────────┐
│  Python Engine   │  │   PostgreSQL    │  │    Redis     │
│                  │  │   + PostGIS     │  │  (Queue +    │
│ - Clash Detect   │  │                 │  │   Cache)     │
│ - Path Routing   │  │ - Projects      │  └──────────────┘
│ - Centerline     │  │ - Rooms         │
│ - Geometry Gen   │  │ - Systems       │
└──────────────────┘  │ - Results       │
                      └─────────────────┘
         ↓
┌──────────────────┐
│   File Storage   │
│   (S3/MinIO)     │
│                  │
│ - BIM Files      │
│ - Exports        │
│ - 3D Models      │
└──────────────────┘
```

---

## 3. Detailed Component Migration

### 3.1 Frontend Components

#### **A. 3D Viewer Component (Three.js)**

**Purpose**: Replace Rhino 3D viewport with web-based visualization

**Key Features:**
```typescript
interface SceneProps {
  systems: MEPSystem[];
  rooms: Room[];
  corridorPath: Curve3D;
  branchLines: Line3D[];
  clashPoints: ClashMarker[];
  selectedSystem?: string;
}

// Main 3D Scene Component
const MEPScene: React.FC<SceneProps> = (props) => {
  return (
    <Canvas camera={{ position: [0, 0, 100], fov: 50 }}>
      <ambientLight intensity={0.5} />
      <directionalLight position={[10, 10, 10]} />
      
      {/* Camera Controls */}
      <OrbitControls />
      
      {/* Grid Helper */}
      <gridHelper args={[100, 100]} />
      
      {/* MEP System Pipes */}
      {props.systems.map(system => (
        <SystemPipe 
          key={system.id}
          geometry={system.mainLine}
          radius={system.radius}
          color={system.color}
          branches={system.branches}
        />
      ))}
      
      {/* Room Boundaries */}
      {props.rooms.map(room => (
        <RoomOutline 
          key={room.id}
          boundary={room.boundary}
          height={2.5}
        />
      ))}
      
      {/* Clash Indicators */}
      {props.clashPoints.map(clash => (
        <ClashMarker 
          key={clash.id}
          position={clash.position}
          severity={clash.overlap}
        />
      ))}
    </Canvas>
  );
};
```

**Geometry Representations:**
- **Pipes**: TubeGeometry following polyline paths
- **Bends**: Curved segments with smooth transitions
- **Rooms**: ExtrudeGeometry from 2D polygons
- **Corridor**: LineGeometry with offset visualization
- **Clashes**: SphereGeometry with color-coded severity

**Interactions:**
- **Orbit/Pan/Zoom**: OrbitControls
- **System Selection**: Raycasting + highlighting
- **Measurement Tools**: Distance measurements
- **Section Views**: Clipping planes
- **Transparency Control**: Material opacity

#### **B. Control Panel Component**

**System Configuration:**
```typescript
interface SystemControlsProps {
  systems: MEPSystem[];
  onSystemUpdate: (id: string, updates: Partial<MEPSystem>) => void;
  onReorder: (newOrder: string[]) => void;
}

const SystemControls: React.FC<SystemControlsProps> = (props) => {
  return (
    <div className="system-controls">
      <h3>MEP Systems</h3>
      
      {/* Drag-and-drop reordering */}
      <DndContext onDragEnd={handleDragEnd}>
        <SortableContext items={props.systems}>
          {props.systems.map(system => (
            <SystemCard 
              key={system.id}
              system={system}
              onEdit={props.onSystemUpdate}
            />
          ))}
        </SortableContext>
      </DndContext>
      
      {/* Add new system */}
      <Button onClick={handleAddSystem}>
        + Add System
      </Button>
    </div>
  );
};
```

**Room Management:**
- Room list with filtering
- Room properties editor
- System assignments per room
- Visual room selection in 3D

**Analysis Panel:**
- Clash detection results table
- Severity sorting
- Auto-fix suggestions
- Export options

#### **C. Data Import/Export**

**Import Workflows:**
1. **Revit JSON Export** - Direct upload of room data
2. **IFC File** - Parse IFC geometry (using web-ifc library)
3. **Manual CSV** - Room definitions spreadsheet
4. **DXF/DWG** - Floor plans (using dxf-parser)

**Export Formats:**
1. **3D Models**: glTF, OBJ, FBX for visualization
2. **BIM Data**: IFC export for coordination
3. **Documentation**: PDF reports with clash lists
4. **CAD Files**: DXF for AutoCAD/Revit import
5. **JSON**: Complete project state

### 3.2 Backend Services

#### **A. Geometry Processing Service (Python)**

**Port existing algorithms to web service:**

```python
# FastAPI endpoint
from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel
from typing import List

app = FastAPI()

class SystemDefinition(BaseModel):
    name: str
    radius: float
    clearance_left: float
    clearance_right: float
    priority: int
    color: str

class ClashDetectionRequest(BaseModel):
    systems: List[SystemDefinition]
    rooms: List[dict]
    corridor_path: List[List[float]]
    config: dict

@app.post("/api/detect-clashes")
async def detect_clashes(
    request: ClashDetectionRequest,
    background_tasks: BackgroundTasks
):
    """
    Run clash detection on provided MEP layout
    Returns job ID for async processing
    """
    job_id = create_job(request)
    background_tasks.add_task(process_clash_detection, job_id, request)
    return {"job_id": job_id, "status": "processing"}

@app.get("/api/jobs/{job_id}")
async def get_job_status(job_id: str):
    """Poll for job completion"""
    return get_job_result(job_id)
```

**Core Algorithms to Port:**
1. **Clash Detection** (`clash_detector.py`)
   - Keep spatial indexing logic
   - Adapt to use standard Python geometries (shapely, numpy)
   - Return clash data as JSON

2. **Polygon Centerline** (`polygon_centerline.py`)
   - Already platform-independent (numpy, scikit-image)
   - Minimal changes needed
   - Add API endpoint

3. **Branch Routing** (`branch_builder.py`)
   - Replace Rhino.Geometry with custom classes
   - Use numpy arrays for points
   - Implement curve offsetting with shapely

4. **Corridor Pathing** (`corridor_path.py`)
   - Rebuild curve operations
   - Use bezier curves or polylines
   - Offset logic with perpendicular vectors

#### **B. Data Management Service**

**Project Storage:**
```typescript
// TypeScript models
interface Project {
  id: string;
  name: string;
  created_at: Date;
  updated_at: Date;
  owner_id: string;
  
  // Design data
  systems: MEPSystem[];
  rooms: Room[];
  corridor_path: Point3D[];
  
  // Results
  clash_results?: ClashResult[];
  layout_version: number;
}

interface Room {
  id: string;
  number: string;
  name: string;
  level: string;
  area_m2: number;
  centroid: Point3D;
  boundary: Point3D[][];
  assigned_systems: string[];
  params: Record<string, any>;
}

interface MEPSystem {
  id: string;
  type: string;
  radius: number;
  clearance_left: number;
  clearance_right: number;
  priority: number;
  color: string;
  main_line?: Polyline3D;
  branch_lines: Polyline3D[];
}
```

**API Endpoints:**
```
POST   /api/projects              - Create new project
GET    /api/projects              - List user projects
GET    /api/projects/:id          - Get project details
PUT    /api/projects/:id          - Update project
DELETE /api/projects/:id          - Delete project

POST   /api/projects/:id/rooms    - Import room data
GET    /api/projects/:id/rooms    - Get rooms
PUT    /api/projects/:id/systems  - Update system configuration

POST   /api/projects/:id/analyze  - Run clash detection
GET    /api/projects/:id/results  - Get analysis results
POST   /api/projects/:id/export   - Export project
```

#### **C. Real-Time Collaboration (Optional Phase 2)**

**WebSocket Integration:**
- Live cursor positions of collaborators
- Real-time system modifications
- Conflict resolution for concurrent edits
- Chat/commenting system

**Technology:**
- Socket.io or native WebSockets
- Operational Transform or CRDT for sync
- User presence management

### 3.3 Algorithm Adaptations

#### **Replacing Rhino.Geometry Classes**

**Current → Web Alternative:**

| Rhino Class | Web Replacement | Implementation |
|-------------|----------------|----------------|
| `Point3d` | Custom class or array | `class Point3D { x, y, z }` or `[x, y, z]` |
| `Vector3d` | Three.js Vector3 | `new THREE.Vector3(x, y, z)` |
| `Curve` | Custom Polyline/Bezier | Array of points with interpolation |
| `NurbsCurve` | Bezier curves | Use bezier-js library |
| `Polyline` | Array of points | `Point3D[]` |
| `Circle` | Three.js Circle | `new THREE.CircleGeometry()` |
| `BoundingBox` | Custom AABB | `{ min: Point3D, max: Point3D }` |

**Geometry Operations:**

```typescript
// Example: Curve offset operation
class Polyline3D {
  points: Point3D[];
  
  offset(distance: number, plane: Plane = Plane.XY): Polyline3D {
    const offsetPoints: Point3D[] = [];
    
    for (let i = 0; i < this.points.length; i++) {
      const prev = this.points[i - 1] || this.points[i];
      const curr = this.points[i];
      const next = this.points[i + 1] || this.points[i];
      
      // Calculate perpendicular vector
      const dir = next.subtract(prev).normalize();
      const perpendicular = plane.rotate90(dir);
      
      // Offset point
      offsetPoints.push(
        curr.add(perpendicular.multiply(distance))
      );
    }
    
    return new Polyline3D(offsetPoints);
  }
  
  closestPoint(testPoint: Point3D): { point: Point3D, t: number } {
    let minDist = Infinity;
    let closestPt: Point3D;
    let closestT = 0;
    
    for (let i = 0; i < this.points.length - 1; i++) {
      const seg = new LineSegment(this.points[i], this.points[i + 1]);
      const { point, t } = seg.closestPoint(testPoint);
      const dist = point.distanceTo(testPoint);
      
      if (dist < minDist) {
        minDist = dist;
        closestPt = point;
        closestT = i + t;
      }
    }
    
    return { point: closestPt, t: closestT };
  }
}
```

**Collision Detection:**
```typescript
class ClashDetector {
  detectClashes(
    systems: MEPSystem[],
    config: ClashConfig
  ): ClashResult[] {
    const clashes: ClashResult[] = [];
    
    // Build spatial index for efficient querying
    const spatialIndex = new RBush<Segment>();
    
    // Index all segments
    for (const system of systems) {
      this.indexSegments(spatialIndex, system);
    }
    
    // Check each segment against nearby segments
    for (const system of systems) {
      for (const segment of system.allSegments()) {
        const bbox = segment.boundingBox().expand(config.searchRadius);
        const nearby = spatialIndex.search(bbox);
        
        for (const other of nearby) {
          if (this.shouldCheck(segment, other)) {
            const clash = this.checkSegmentClash(
              segment, 
              other, 
              config
            );
            if (clash) {
              clashes.push(clash);
            }
          }
        }
      }
    }
    
    // Cluster and resolve
    return this.clusterAndResolve(clashes, config);
  }
}
```

---

## 4. Migration Strategy

### 4.1 Phase 1: Core Infrastructure (6-8 weeks)

**Week 1-2: Setup & Planning**
- Set up development environment
- Create repository structure
- Configure CI/CD pipeline
- Set up databases (PostgreSQL + Redis)
- Design database schema
- Create API specification (OpenAPI)

**Week 3-4: Basic Frontend**
- Create React application with TypeScript
- Set up Three.js scene
- Implement basic 3D viewer with controls
- Create main layout and navigation
- Implement project list/create UI

**Week 5-6: Backend API Foundation**
- Set up Express/FastAPI server
- Implement authentication (JWT)
- Create project CRUD endpoints
- Implement file upload handling
- Set up job queue system

**Week 7-8: Data Import**
- JSON room data parser
- Corridor path import
- System configuration UI
- Data validation and error handling

**Deliverables:**
- Working web application skeleton
- User can create projects
- User can import room data (JSON)
- Basic 3D visualization of rooms
- No clash detection yet

### 4.2 Phase 2: Geometry & Visualization (6-8 weeks)

**Week 9-10: 3D Geometry Engine**
- Port basic geometry classes (Point3D, Vector3D, Polyline3D)
- Implement curve operations (offset, copy, translate)
- Create spatial utility functions
- Unit tests for geometry operations

**Week 11-12: System Layout Generation**
- Port `geometry_builder.py` logic
- Implement system row generation
- Create corridor path following
- Render pipes as tubes in Three.js
- System color coding and labeling

**Week 13-14: Branch Generation**
- Port `branch_builder.py` algorithm
- Implement room-to-main-line connections
- Create L-shaped and T-shaped branches
- 3D routing with vertical drops
- Tree-like branching logic

**Week 15-16: Advanced Visualization**
- Material shaders for pipes
- Transparency and highlighting
- Section cut views
- Measurement tools
- Camera presets (top, side, perspective)
- Screenshot/video export

**Deliverables:**
- Complete 3D visualization of MEP layout
- Interactive system configuration
- Branch connections to rooms
- Professional rendering quality

### 4.3 Phase 3: Clash Detection (4-6 weeks)

**Week 17-18: Collision Algorithm**
- Port `clash_detector.py` core logic
- Implement spatial indexing (R-tree)
- Segment-to-segment collision
- Overlap depth calculation
- Clash clustering

**Week 19-20: Resolution & Bending**
- Priority-based resolution
- Automatic bend generation
- Control point placement
- Pipe surface regeneration
- Smooth curve interpolation

**Week 21-22: Results UI**
- Clash results table
- Sorting and filtering
- 3D markers at clash locations
- Click to inspect clash details
- Before/after comparison view
- Export clash report (PDF)

**Deliverables:**
- Functional clash detection
- Automatic bend resolution
- Clash reporting
- Visual clash indicators

### 4.4 Phase 4: Polish & Production (4-6 weeks)

**Week 23-24: Export & Integration**
- glTF/OBJ/FBX export
- DXF export for CAD
- IFC export for BIM coordination
- PDF report generation
- JSON project export/import

**Week 25-26: Performance & Optimization**
- Large project handling (1000+ rooms)
- Geometry LOD (Level of Detail)
- Lazy loading and pagination
- Worker threads for heavy computation
- Caching strategies

**Week 27-28: Testing & Documentation**
- End-to-end testing
- User acceptance testing
- Performance benchmarks
- User documentation
- Video tutorials
- API documentation

**Deliverables:**
- Production-ready application
- Complete documentation
- Deployment on cloud infrastructure

### 4.5 Phase 5: Advanced Features (Optional, 6-8 weeks)

- Real-time collaboration
- Version history and branching
- Mobile responsive design
- Parametric design tools
- Cost estimation integration
- BIM integration plugins (Revit add-in)
- AI-powered optimization suggestions
- Multi-building projects

---

## 5. Key Technical Challenges & Solutions

### 5.1 Challenge: Rhino Geometry Dependency

**Problem:** Heavy reliance on Rhino.Geometry library for 3D operations

**Solution:**
1. Create abstraction layer for geometry operations
2. Implement core operations using Three.js and math libraries
3. Use existing libraries:
   - `three.js` - 3D math and rendering
   - `shapely` (Python) - 2D geometric operations
   - `turf.js` - Geospatial operations
   - `earcut` - Polygon triangulation

### 5.2 Challenge: Performance with Large Datasets

**Problem:** 1000+ rooms and 10,000+ pipe segments

**Solution:**
1. **Spatial Indexing**: R-tree for fast proximity queries
2. **Level of Detail**: Simplify distant geometry
3. **Frustum Culling**: Only render visible objects
4. **Web Workers**: Offload computation from main thread
5. **Instancing**: Reuse geometry for repeated elements
6. **Chunking**: Load geometry in sections

### 5.3 Challenge: Accurate Clash Detection

**Problem:** Maintaining detection accuracy without Rhino's robust geometry engine

**Solution:**
1. Port proven algorithms from current system
2. Extensive unit testing with known cases
3. Visual debugging tools for inspection
4. Tolerance tuning parameters
5. Validation against current system outputs

### 5.4 Challenge: Smooth Curves and Bends

**Problem:** Creating smooth pipe bends that look natural

**Solution:**
1. **Bezier Curves**: Cubic bezier for smooth transitions
2. **Catmull-Rom Splines**: Natural-looking curves through points
3. **Three.js TubeGeometry**: Follows any curve path
4. **Control Point Optimization**: Minimize energy/curvature
5. **Constant Radius**: Maintain pipe diameter through bends

### 5.5 Challenge: Cross-Platform Compatibility

**Problem:** Different browsers, devices, and screen sizes

**Solution:**
1. **Responsive Design**: Adapt UI to screen size
2. **WebGL Compatibility**: Detect and fallback
3. **Touch Controls**: Support mobile gestures
4. **Progressive Enhancement**: Core features work everywhere
5. **Browser Testing**: Chrome, Firefox, Safari, Edge

---

## 6. Data Model & File Formats

### 6.1 Project Structure

```json
{
  "project": {
    "id": "uuid",
    "name": "Building A - MEP Layout",
    "version": "1.0",
    "created": "2026-02-15T10:00:00Z",
    "modified": "2026-02-17T14:30:00Z",
    
    "settings": {
      "units": "meters",
      "tolerance": 0.01,
      "clash_config": {
        "cluster_distance": 2.0,
        "overlap_threshold": 0.5,
        "safety_margin": 1.0,
        "sample_distance": 5.0
      }
    },
    
    "systems": [
      {
        "id": "sys-001",
        "type": "Vent Bath",
        "radius": 0.125,
        "clearance_left": 0.07,
        "clearance_right": 0.025,
        "color": "#0000FF",
        "priority": 30,
        "visible": true,
        "main_line": {
          "points": [[x1, y1, z1], [x2, y2, z2], ...]
        },
        "branches": [
          {
            "id": "branch-001",
            "room_id": "room-103",
            "points": [[x1, y1, z1], [x2, y2, z2], ...]
          }
        ]
      }
    ],
    
    "rooms": [
      {
        "id": "room-001",
        "number": "L04.APT.104.A",
        "name": "Kitchen",
        "level": "L04",
        "area_m2": 12.5,
        "centroid": [x, y, z],
        "boundary": [[[x1, y1, z1], [x2, y2, z2], ...]],
        "assigned_systems": ["Drainage", "Water", "Gas", "Vent Kitchens"],
        "connection_points": {
          "Drainage": [x, y, z],
          "Water": [x, y, z],
          "Gas": [x, y, z]
        }
      }
    ],
    
    "corridor_path": {
      "points": [[x1, y1, z1], [x2, y2, z2], ...],
      "type": "polyline"
    },
    
    "clash_results": {
      "timestamp": "2026-02-17T14:30:00Z",
      "total_clashes": 15,
      "resolved": 12,
      "unresolved": 3,
      "clashes": [
        {
          "id": "clash-001",
          "system_a": "sys-001",
          "system_b": "sys-002",
          "position": [x, y, z],
          "overlap": 0.05,
          "severity": "medium",
          "resolved": true,
          "resolution": {
            "type": "bend",
            "affected_system": "sys-002",
            "bend_points": [[x1, y1, z1], [x2, y2, z2]]
          }
        }
      ]
    }
  }
}
```

### 6.2 Import Formats

**1. Revit JSON Export (Current)**
- Direct import of existing format
- Parser to extract rooms and properties
- System assignment rules

**2. IFC (Industry Foundation Classes)**
- Standard BIM format
- Use `web-ifc` library
- Extract spaces and equipment

**3. CSV Room Schedule**
```csv
Number,Name,Level,Area,Centroid_X,Centroid_Y,Systems
L04.APT.104.A,Kitchen,L04,12.5,-6.72,27.10,"Drainage,Water,Gas"
```

### 6.3 Export Formats

**1. glTF 2.0 (3D Visualization)**
- Industry standard 3D format
- Opens in any 3D viewer
- Preserves materials and colors

**2. DXF (AutoCAD)**
- 2D/3D CAD format
- Polylines for pipe centerlines
- Layers for different systems

**3. IFC (BIM Coordination)**
- Export back to BIM ecosystem
- Equipment and pipe objects
- Relationships and properties

**4. PDF Report**
- Project summary
- Clash list with locations
- 3D renderings and diagrams
- System specifications

---

## 7. User Interface Design

### 7.1 Application Layout

```
┌─────────────────────────────────────────────────────────────┐
│ 🏗️ Morphosis MEP Designer          [User] [Settings] [Help]│
├─────────────┬───────────────────────────────────────────────┤
│             │                                               │
│  Projects   │                                               │
│  ─────────  │                                               │
│  Building A │          3D VIEWPORT (Three.js)               │
│  Building B │                                               │
│  + New      │         [Interactive 3D Scene]                │
│             │                                               │
├─────────────┤                                               │
│             │                                               │
│  Systems    │                                               │
│  ─────────  │                                               │
│  🟦 Vent    │                                               │
│  🟪 Water   │                                               │
│  🟥 Gas     │                                               │
│  [+ Add]    │                                               │
│             │                                               │
├─────────────┤───────────────────────────────────────────────┤
│             │ 📋 Status: Ready  |  Clashes: 0  |  Rooms: 45 │
└─────────────┴───────────────────────────────────────────────┘
```

### 7.2 Key Screens

**1. Dashboard**
- List of projects
- Recent activity
- Quick actions (New Project, Import)

**2. Project Editor** (Main View)
- 3D viewport (center, largest)
- System list (left sidebar)
- Room list (left sidebar, collapsible)
- Properties panel (right sidebar)
- Toolbar (top): View controls, Analysis, Export
- Status bar (bottom)

**3. Clash Analysis View**
- Split view: 3D scene + Results table
- Filter controls
- Severity indicators
- Auto-fix button
- Export clash report

**4. Import Wizard**
- Drag-and-drop file upload
- Format selection
- Data mapping
- Preview imported data
- Confirm import

**5. Export Dialog**
- Format selection
- Options configuration
- Preview
- Download

### 7.3 Interaction Patterns

**3D Viewport:**
- **Left Click + Drag**: Rotate camera (orbit)
- **Right Click + Drag**: Pan camera
- **Scroll**: Zoom in/out
- **Click Object**: Select system/room
- **Double Click**: Focus on object
- **Shift + Click**: Multi-select

**Keyboard Shortcuts:**
- `F`: Fit view to selection
- `T`: Top view
- `S`: Side view
- `P`: Perspective view
- `G`: Toggle grid
- `H`: Hide selected
- `Ctrl+Z`: Undo
- `Ctrl+Y`: Redo
- `Delete`: Remove selected

---

## 8. Deployment & Infrastructure

### 8.1 Development Environment

```yaml
# docker-compose.yml
version: '3.8'

services:
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    volumes:
      - ./frontend:/app
    environment:
      - NODE_ENV=development
      - REACT_APP_API_URL=http://localhost:4000
  
  backend:
    build: ./backend
    ports:
      - "4000:4000"
    volumes:
      - ./backend:/app
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/morphosis
      - REDIS_URL=redis://redis:6379
    depends_on:
      - db
      - redis
  
  python-engine:
    build: ./python-engine
    volumes:
      - ./python-engine:/app
    environment:
      - REDIS_URL=redis://redis:6379
    depends_on:
      - redis
  
  db:
    image: postgis/postgis:15-3.3
    ports:
      - "5432:5432"
    environment:
      - POSTGRES_DB=morphosis
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
    volumes:
      - postgres-data:/var/lib/postgresql/data
  
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis-data:/data

volumes:
  postgres-data:
  redis-data:
```

### 8.2 Production Deployment

**Hosting Options:**

**Option 1: Cloud Platform (AWS/Azure/GCP)**
- **Frontend**: S3 + CloudFront (static hosting + CDN)
- **Backend**: ECS/EKS (containerized services)
- **Database**: RDS PostgreSQL
- **Cache**: ElastiCache Redis
- **Storage**: S3 for files
- **Load Balancer**: ALB/NLB

**Option 2: Self-Hosted (On-Premise)**
- **Frontend**: Nginx serving static files
- **Backend**: Docker Swarm or Kubernetes
- **Database**: PostgreSQL cluster
- **Cache**: Redis cluster
- **Storage**: Network-attached storage (NAS)
- **Load Balancer**: HAProxy or Nginx

**Scaling Strategy:**
- Horizontal scaling for API servers
- Read replicas for database
- Redis cluster for cache
- CDN for global distribution
- Queue workers for background jobs

### 8.3 Monitoring & Logging

**Application Monitoring:**
- Prometheus + Grafana for metrics
- Error tracking: Sentry
- Uptime monitoring: Pingdom/UptimeRobot
- Performance: Lighthouse CI

**Logging:**
- Centralized logging: ELK Stack (Elasticsearch, Logstash, Kibana)
- Structured JSON logs
- Log levels: ERROR, WARN, INFO, DEBUG
- Request tracing

**Alerts:**
- High error rate
- Slow response times
- Database connection issues
- Disk space warnings
- Security events

---

## 9. Testing Strategy

### 9.1 Unit Tests

**Frontend:**
- Jest for JavaScript/TypeScript
- React Testing Library for components
- Mock Three.js for 3D tests

**Backend:**
- Pytest for Python
- Jest for Node.js
- Mock external services

**Geometry Engine:**
- Test mathematical operations
- Known inputs → expected outputs
- Edge cases (parallel lines, coincident points)

### 9.2 Integration Tests

- API endpoint tests
- Database transactions
- File upload/processing
- Job queue execution

### 9.3 End-to-End Tests

- Playwright or Cypress
- User workflows:
  - Create project
  - Import room data
  - Configure systems
  - Run clash detection
  - Export results

### 9.4 Performance Tests

- Load testing: Artillery or k6
- 1000+ rooms
- 10,000+ pipe segments
- Concurrent users
- Response time targets:
  - Page load: < 2 seconds
  - API requests: < 500ms
  - Clash detection: < 30 seconds for typical project

### 9.5 Visual Regression Tests

- Percy or BackstopJS
- Screenshot comparison
- Ensure 3D rendering consistency

---

## 10. Security Considerations

### 10.1 Authentication & Authorization

- JWT-based authentication
- Role-based access control (RBAC):
  - Admin: Full system access
  - Project Manager: Create/delete projects
  - Designer: Edit projects
  - Viewer: Read-only access
- OAuth integration (Google, Microsoft)

### 10.2 Data Security

- Encryption at rest (database)
- Encryption in transit (HTTPS/TLS)
- Secure file uploads (virus scanning)
- Input validation and sanitization
- SQL injection prevention (parameterized queries)
- XSS prevention (Content Security Policy)

### 10.3 Infrastructure Security

- Firewall rules
- VPC network isolation
- Regular security patches
- Dependency vulnerability scanning (Snyk, Dependabot)
- Secrets management (AWS Secrets Manager, Vault)
- Audit logging

---

## 11. Cost Estimation

### 11.1 Development Costs

**Team:**
- 1 Full-stack Developer (React + Node.js)
- 1 Python Developer (Geometry algorithms)
- 1 Three.js/3D Graphics Developer
- 1 UI/UX Designer (part-time)
- 1 DevOps Engineer (part-time)

**Timeline:** 26-30 weeks (6-7 months)

**Development Cost:** $150,000 - $250,000 (depending on location and team rates)

### 11.2 Infrastructure Costs (Monthly, Cloud)

**Small Scale (< 50 users):**
- Compute: $200-300
- Database: $100-150
- Storage: $50-100
- CDN: $50-100
- **Total:** ~$400-650/month

**Medium Scale (50-200 users):**
- Compute: $500-800
- Database: $300-500
- Storage: $100-200
- CDN: $100-200
- **Total:** ~$1,000-1,700/month

**Large Scale (200+ users):**
- Compute: $1,500-3,000
- Database: $800-1,500
- Storage: $300-500
- CDN: $200-400
- **Total:** ~$2,800-5,400/month

### 11.3 Maintenance Costs (Annual)

- Bug fixes and minor updates: $20,000-40,000
- Security updates: $10,000-20,000
- Infrastructure management: $15,000-30,000
- **Total:** $45,000-90,000/year

---

## 12. Risks & Mitigation

### 12.1 Technical Risks

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Performance issues with large projects | High | Medium | Early performance testing, optimization, LOD |
| Geometry algorithm accuracy | High | Low | Extensive testing against current system |
| Browser compatibility | Medium | Low | Progressive enhancement, polyfills |
| 3D rendering issues | Medium | Medium | Fallback rendering modes, WebGL detection |

### 12.2 Project Risks

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Scope creep | High | High | Strict phase boundaries, change control |
| Timeline delays | Medium | Medium | Buffer time, agile methodology |
| Team availability | Medium | Low | Cross-training, documentation |
| Budget overrun | High | Medium | Regular reviews, prioritization |

### 12.3 Business Risks

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| User adoption | High | Medium | Early user testing, training, documentation |
| Competition | Medium | Low | Focus on unique features, better UX |
| Technology obsolescence | Low | Low | Use mature, stable technologies |

---

## 13. Success Metrics

### 13.1 Technical Metrics

- **Performance:**
  - Page load time < 2 seconds
  - 3D rendering at 60 FPS
  - Clash detection < 30 seconds (500 rooms)
  - API response time < 500ms

- **Reliability:**
  - 99.5% uptime
  - Zero data loss
  - < 1% error rate

- **Quality:**
  - > 80% code coverage
  - Zero critical security vulnerabilities
  - Accessibility (WCAG 2.1 AA)

### 13.2 User Metrics

- **Adoption:**
  - 50+ active projects in first 3 months
  - 80% of users complete onboarding
  - < 5% churn rate

- **Engagement:**
  - Average 2 hours per session
  - 3+ projects per user
  - Daily active users growth

- **Satisfaction:**
  - NPS score > 50
  - < 10% support tickets
  - Positive user feedback

---

## 14. Next Steps & Planning

### 14.1 Immediate Actions (Before Development)

1. **Stakeholder Review**
   - Review this document with team
   - Gather feedback and concerns
   - Adjust scope and timeline

2. **Technical Proof of Concept**
   - Build simple Three.js scene with pipe
   - Test clash detection algorithm port
   - Validate polygon centerline in browser

3. **Design Mockups**
   - Create UI/UX designs
   - User flow diagrams
   - Get feedback from potential users

4. **Development Setup**
   - Set up repositories
   - Configure development environment
   - Establish coding standards

### 14.2 Decision Points

**Critical Decisions Needed:**

1. **Backend Language:** Node.js vs Python FastAPI
   - Node.js: Consistency with frontend
   - Python: Keep existing algorithms with minimal changes
   - **Recommendation:** Python FastAPI for easier porting

2. **Deployment:** Cloud vs Self-Hosted
   - Cloud: Easier scaling, maintenance
   - Self-hosted: More control, potentially lower cost
   - **Recommendation:** Start with cloud, offer self-hosted later

3. **Collaboration Features:** Phase 1 or Phase 5?
   - Phase 1: Competitive advantage but longer timeline
   - Phase 5: Faster initial release
   - **Recommendation:** Phase 5 (focus on core features first)

4. **Mobile Support:** Responsive vs Native App
   - Responsive: Works on mobile browser
   - Native: Better performance, app store presence
   - **Recommendation:** Responsive first, native if demand grows

### 14.3 Resource Allocation

**Must Have (Phase 1-3):**
- Core 3D visualization ✓
- System layout generation ✓
- Clash detection ✓
- Import/Export ✓
- Project management ✓

**Should Have (Phase 4):**
- PDF reports ✓
- Performance optimization ✓
- Multiple export formats ✓

**Nice to Have (Phase 5):**
- Real-time collaboration
- Mobile app
- AI optimization
- BIM plugins

---

## 15. Conclusion

This migration plan outlines a comprehensive path to transform the Morphosis MEP system from a Rhino/Grasshopper-dependent desktop tool to a modern, web-based application. The phased approach allows for:

1. **Incremental Delivery**: Value delivered early and often
2. **Risk Management**: Technical challenges addressed systematically
3. **Flexibility**: Scope adjustments based on feedback
4. **Quality**: Testing and validation at each phase

**Key Benefits of Web Migration:**
- ✅ Platform independence (Windows, Mac, Linux, tablets)
- ✅ No expensive Rhino licenses required
- ✅ Accessible from anywhere (cloud-based)
- ✅ Modern, intuitive user interface
- ✅ Collaboration capabilities
- ✅ Easier updates and maintenance
- ✅ Integration with other web services
- ✅ Scalable architecture

**Timeline Summary:**
- **Phase 1-3**: 16-22 weeks (Core functionality)
- **Phase 4**: +4-6 weeks (Polish & production)
- **Phase 5**: +6-8 weeks (Advanced features, optional)
- **Total**: 6-9 months to production-ready application

**Estimated Investment:**
- Development: $150,000 - $250,000
- Infrastructure (Year 1): $5,000 - $20,000
- Maintenance (Annual): $45,000 - $90,000

**Recommendations:**
1. Start with technical proof of concept (2 weeks)
2. Get stakeholder buy-in and funding
3. Assemble development team
4. Begin Phase 1 development
5. Run weekly demos and gather feedback
6. Launch MVP after Phase 3 (4-5 months)
7. Iterate based on user feedback

This plan provides a solid foundation for discussion and planning. The next step is to review with stakeholders, adjust priorities, and commit to development resources.

---

## Appendices

### Appendix A: Technology Comparison

| Aspect | Current (Rhino/GH) | Proposed (Web) |
|--------|-------------------|----------------|
| Platform | Windows Desktop | Cross-platform Web |
| Cost | $995 Rhino license | Free to use, hosting costs |
| Accessibility | Single workstation | Anywhere with internet |
| Collaboration | File sharing only | Real-time (future) |
| Updates | Manual reinstall | Automatic |
| Learning Curve | High (Grasshopper) | Medium (web UI) |
| Performance | Excellent | Good (WebGL limitations) |
| Customization | Python scripting | Plugin system (future) |

### Appendix B: Three.js Resources

**Learning Resources:**
- [Three.js Documentation](https://threejs.org/docs/)
- [Three.js Journey](https://threejs-journey.com/) - Comprehensive course
- [Three.js Examples](https://threejs.org/examples/)
- [React Three Fiber Docs](https://docs.pmnd.rs/react-three-fiber)

**Key Concepts for MEP Visualization:**
- TubeGeometry: Creating pipes along curves
- ExtrudeGeometry: Creating 3D shapes from 2D polygons
- Raycasting: Object picking and selection
- OrbitControls: Camera manipulation
- Clipping Planes: Section views
- Custom Shaders: Advanced materials

### Appendix C: Sample Code Structure

```
morphosis-web/
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── 3D/
│   │   │   │   ├── Scene.tsx
│   │   │   │   ├── SystemPipe.tsx
│   │   │   │   ├── RoomOutline.tsx
│   │   │   │   └── ClashMarker.tsx
│   │   │   ├── UI/
│   │   │   │   ├── ProjectList.tsx
│   │   │   │   ├── SystemControls.tsx
│   │   │   │   ├── ClashResults.tsx
│   │   │   │   └── ImportWizard.tsx
│   │   │   └── Layout/
│   │   │       ├── MainLayout.tsx
│   │   │       └── Sidebar.tsx
│   │   ├── lib/
│   │   │   ├── geometry/
│   │   │   │   ├── Point3D.ts
│   │   │   │   ├── Vector3D.ts
│   │   │   │   ├── Polyline3D.ts
│   │   │   │   └── BoundingBox.ts
│   │   │   ├── api/
│   │   │   │   └── client.ts
│   │   │   └── state/
│   │   │       └── store.ts
│   │   ├── types/
│   │   │   ├── project.ts
│   │   │   ├── system.ts
│   │   │   └── room.ts
│   │   └── App.tsx
│   ├── package.json
│   └── tsconfig.json
│
├── backend/
│   ├── src/
│   │   ├── routes/
│   │   │   ├── projects.ts
│   │   │   ├── systems.ts
│   │   │   └── analysis.ts
│   │   ├── services/
│   │   │   ├── projectService.ts
│   │   │   ├── fileService.ts
│   │   │   └── queueService.ts
│   │   ├── models/
│   │   │   ├── Project.ts
│   │   │   ├── System.ts
│   │   │   └── Room.ts
│   │   └── server.ts
│   ├── package.json
│   └── tsconfig.json
│
├── python-engine/
│   ├── src/
│   │   ├── clash_detector.py
│   │   ├── polygon_centerline.py
│   │   ├── geometry_utils.py
│   │   └── api.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── docker-compose.yml
└── README.md
```

### Appendix D: Database Schema (PostgreSQL)

```sql
-- Projects
CREATE TABLE projects (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW(),
  owner_id UUID REFERENCES users(id),
  settings JSONB,
  corridor_path JSONB
);

-- Rooms
CREATE TABLE rooms (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
  number VARCHAR(100) NOT NULL,
  name VARCHAR(255),
  level VARCHAR(50),
  area_m2 FLOAT,
  centroid POINT, -- PostGIS geometry
  boundary POLYGON, -- PostGIS geometry
  assigned_systems JSONB,
  params JSONB,
  UNIQUE(project_id, number)
);

-- Systems
CREATE TABLE systems (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
  type VARCHAR(100) NOT NULL,
  radius FLOAT NOT NULL,
  clearance_left FLOAT,
  clearance_right FLOAT,
  priority INT,
  color VARCHAR(7),
  main_line JSONB,
  visible BOOLEAN DEFAULT true
);

-- Branches
CREATE TABLE branches (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  system_id UUID REFERENCES systems(id) ON DELETE CASCADE,
  room_id UUID REFERENCES rooms(id) ON DELETE CASCADE,
  geometry JSONB -- polyline points
);

-- Clash Results
CREATE TABLE clash_results (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
  system_a_id UUID REFERENCES systems(id),
  system_b_id UUID REFERENCES systems(id),
  position POINT, -- PostGIS geometry
  overlap FLOAT,
  severity VARCHAR(20),
  resolved BOOLEAN DEFAULT false,
  resolution JSONB,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Create spatial index
CREATE INDEX rooms_boundary_idx ON rooms USING GIST(boundary);
CREATE INDEX clash_results_position_idx ON clash_results USING GIST(position);
```

---

**Document Status:** Draft for Review  
**Next Review:** After stakeholder feedback  
**Owner:** Development Team  
**Contact:** [Your contact information]

---

*This document will be updated as the project progresses and decisions are made.*
