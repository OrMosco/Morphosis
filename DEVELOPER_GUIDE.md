# Developer Implementation Guide - MEP Web Application

**Project**: Morphosis MEP System - Web Migration  
**Target**: Build a web-based MEP clash detection and layout tool using Three.js  
**Timeline**: 6-9 months  
**Tech Stack**: React + TypeScript + Three.js + Python FastAPI + PostgreSQL

---

## 🎯 Project Goal

Build a web application that replaces the current Rhino/Grasshopper desktop tool with a browser-based system for:
- MEP system layout generation
- 3D visualization of pipes and rooms
- Automatic clash detection
- Priority-based conflict resolution
- Export to multiple formats (glTF, DXF, IFC, PDF)

---

## 📋 Prerequisites

### Required Skills
- **Frontend**: React, TypeScript, Three.js
- **Backend**: Python, FastAPI or Node.js
- **Database**: PostgreSQL, spatial queries
- **3D Math**: Vectors, curves, collision detection
- **DevOps**: Docker, CI/CD basics

### Development Environment Setup

```bash
# Required Software
- Node.js 18+ LTS
- Python 3.10+
- PostgreSQL 15+ with PostGIS extension
- Docker Desktop
- Git
- VS Code (recommended) or similar IDE

# Install Node.js dependencies (will be created in steps below)
npm install

# Install Python dependencies
pip install fastapi uvicorn sqlalchemy psycopg2-binary numpy scipy scikit-image matplotlib
```

---

## 🏗️ Project Structure

Create this directory structure:

```
morphosis-web/
├── frontend/                   # React + TypeScript + Three.js
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── 3D/            # Three.js components
│   │   │   ├── UI/            # React UI components
│   │   │   └── Layout/        # Page layouts
│   │   ├── lib/
│   │   │   ├── geometry/      # 3D math classes
│   │   │   ├── api/           # API client
│   │   │   └── state/         # State management
│   │   ├── types/             # TypeScript interfaces
│   │   └── App.tsx
│   ├── package.json
│   └── tsconfig.json
│
├── backend/                    # Python FastAPI
│   ├── src/
│   │   ├── api/               # API routes
│   │   ├── services/          # Business logic
│   │   ├── models/            # Database models
│   │   ├── algorithms/        # Port from existing code
│   │   └── main.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── database/                   # Database scripts
│   ├── init.sql
│   └── migrations/
│
├── docker-compose.yml
└── README.md
```

---

## 📅 Implementation Plan - Step by Step

---

## PHASE 1: PROJECT SETUP (Week 1-2)

### Step 1.1: Initialize Frontend Application

```bash
# Create React app with TypeScript
npx create-react-app frontend --template typescript
cd frontend

# Install Three.js and related packages
npm install three @react-three/fiber @react-three/drei
npm install @types/three

# Install UI library
npm install @mui/material @mui/icons-material @emotion/react @emotion/styled

# Install state management
npm install zustand

# Install utilities
npm install axios date-fns

# Install dev dependencies
npm install -D @types/node
```

**Deliverable**: Working React app that runs with `npm start`

### Step 1.2: Initialize Backend Application

```bash
# Create backend directory
mkdir -p backend/src
cd backend

# Create requirements.txt
cat > requirements.txt << 'EOF'
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
alembic==1.12.1
pydantic==2.5.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
numpy==1.24.3
scipy==1.11.4
scikit-image==0.21.0
matplotlib==3.7.2
EOF

# Install packages
pip install -r requirements.txt

# Create main.py
cat > src/main.py << 'EOF'
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Morphosis MEP API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Morphosis MEP API", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
EOF

# Run the server
uvicorn src.main:app --reload
```

**Test**: Visit `http://localhost:8000` and `http://localhost:8000/docs` (FastAPI auto-docs)

**Deliverable**: Running API server with interactive documentation

### Step 1.3: Setup Database

```bash
# Create docker-compose.yml in project root
cat > docker-compose.yml << 'EOF'
version: '3.8'

services:
  postgres:
    image: postgis/postgis:15-3.3
    container_name: morphosis-db
    environment:
      POSTGRES_DB: morphosis
      POSTGRES_USER: morphosis_user
      POSTGRES_PASSWORD: morphosis_pass
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    container_name: morphosis-redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
EOF

# Start database
docker-compose up -d

# Test connection
psql postgresql://morphosis_user:morphosis_pass@localhost:5432/morphosis
```

**Deliverable**: Running PostgreSQL with PostGIS and Redis

### Step 1.4: Create Database Schema

```sql
-- database/init.sql

-- Enable PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Projects table
CREATE TABLE projects (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    owner_id UUID REFERENCES users(id) ON DELETE CASCADE,
    settings JSONB DEFAULT '{}',
    corridor_path JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Rooms table
CREATE TABLE rooms (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
    room_number VARCHAR(100) NOT NULL,
    room_name VARCHAR(255),
    level VARCHAR(50),
    area_m2 FLOAT,
    centroid GEOMETRY(Point, 0),
    boundary GEOMETRY(Polygon, 0),
    assigned_systems JSONB DEFAULT '[]',
    params JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(project_id, room_number)
);

-- Systems table
CREATE TABLE systems (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
    system_type VARCHAR(100) NOT NULL,
    radius FLOAT NOT NULL,
    clearance_left FLOAT DEFAULT 0,
    clearance_right FLOAT DEFAULT 0,
    priority INT DEFAULT 50,
    color VARCHAR(7),
    main_line JSONB,
    visible BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Branches table
CREATE TABLE branches (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    system_id UUID REFERENCES systems(id) ON DELETE CASCADE,
    room_id UUID REFERENCES rooms(id) ON DELETE CASCADE,
    geometry JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Clash results table
CREATE TABLE clash_results (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
    system_a_id UUID REFERENCES systems(id),
    system_b_id UUID REFERENCES systems(id),
    position GEOMETRY(Point, 0),
    overlap FLOAT,
    severity VARCHAR(20),
    resolved BOOLEAN DEFAULT false,
    resolution JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create spatial indexes
CREATE INDEX idx_rooms_centroid ON rooms USING GIST(centroid);
CREATE INDEX idx_rooms_boundary ON rooms USING GIST(boundary);
CREATE INDEX idx_clash_position ON clash_results USING GIST(position);

-- Create regular indexes
CREATE INDEX idx_projects_owner ON projects(owner_id);
CREATE INDEX idx_rooms_project ON rooms(project_id);
CREATE INDEX idx_systems_project ON systems(project_id);
CREATE INDEX idx_branches_system ON branches(system_id);
CREATE INDEX idx_branches_room ON branches(room_id);
```

**Apply schema**:
```bash
psql postgresql://morphosis_user:morphosis_pass@localhost:5432/morphosis < database/init.sql
```

**Deliverable**: Database with all tables and indexes

---

## PHASE 2: CORE FRONTEND (Week 3-4)

### Step 2.1: Create Basic 3D Scene

Create `frontend/src/components/3D/Scene.tsx`:

```typescript
import { Canvas } from '@react-three/fiber';
import { OrbitControls, Grid, Sky } from '@react-three/drei';
import { FC } from 'react';

interface SceneProps {
  children?: React.ReactNode;
}

export const Scene: FC<SceneProps> = ({ children }) => {
  return (
    <Canvas
      camera={{ position: [10, 10, 10], fov: 50 }}
      style={{ width: '100%', height: '100vh' }}
    >
      {/* Lighting */}
      <ambientLight intensity={0.5} />
      <directionalLight position={[10, 10, 5]} intensity={1} />
      
      {/* Sky */}
      <Sky sunPosition={[100, 20, 100]} />
      
      {/* Grid */}
      <Grid
        args={[100, 100]}
        cellSize={1}
        cellThickness={0.5}
        cellColor="#6f6f6f"
        sectionSize={10}
        sectionThickness={1}
        sectionColor="#9d4b4b"
        fadeDistance={200}
        fadeStrength={1}
      />
      
      {/* Camera controls */}
      <OrbitControls makeDefault />
      
      {/* Children components (pipes, rooms, etc.) */}
      {children}
    </Canvas>
  );
};
```

**Test**: Import Scene in App.tsx and render it. You should see a 3D grid.

### Step 2.2: Create Geometry Classes

Create `frontend/src/lib/geometry/Point3D.ts`:

```typescript
export class Point3D {
  constructor(
    public x: number,
    public y: number,
    public z: number
  ) {}

  add(other: Point3D): Point3D {
    return new Point3D(this.x + other.x, this.y + other.y, this.z + other.z);
  }

  subtract(other: Point3D): Point3D {
    return new Point3D(this.x - other.x, this.y - other.y, this.z - other.z);
  }

  multiply(scalar: number): Point3D {
    return new Point3D(this.x * scalar, this.y * scalar, this.z * scalar);
  }

  distanceTo(other: Point3D): number {
    const dx = this.x - other.x;
    const dy = this.y - other.y;
    const dz = this.z - other.z;
    return Math.sqrt(dx * dx + dy * dy + dz * dz);
  }

  toArray(): [number, number, number] {
    return [this.x, this.y, this.z];
  }

  normalize(): Point3D {
    const length = Math.sqrt(this.x * this.x + this.y * this.y + this.z * this.z);
    if (length === 0) return new Point3D(0, 0, 0);
    return new Point3D(this.x / length, this.y / length, this.z / length);
  }

  static fromArray(arr: number[]): Point3D {
    return new Point3D(arr[0] || 0, arr[1] || 0, arr[2] || 0);
  }
}
```

Create `frontend/src/lib/geometry/Polyline3D.ts`:

```typescript
import { Point3D } from './Point3D';

export class Polyline3D {
  constructor(public points: Point3D[]) {}

  get length(): number {
    let total = 0;
    for (let i = 0; i < this.points.length - 1; i++) {
      total += this.points[i].distanceTo(this.points[i + 1]);
    }
    return total;
  }

  closestPoint(testPoint: Point3D): { point: Point3D; t: number; segmentIndex: number } {
    let minDist = Infinity;
    let closestPt = this.points[0];
    let closestT = 0;
    let closestSegment = 0;

    for (let i = 0; i < this.points.length - 1; i++) {
      const p1 = this.points[i];
      const p2 = this.points[i + 1];
      
      // Project point onto line segment
      const v = p2.subtract(p1);
      const w = testPoint.subtract(p1);
      
      const c1 = this.dot(w, v);
      const c2 = this.dot(v, v);
      
      let t = 0;
      if (c2 !== 0) {
        t = Math.max(0, Math.min(1, c1 / c2));
      }
      
      const projection = p1.add(v.multiply(t));
      const dist = testPoint.distanceTo(projection);
      
      if (dist < minDist) {
        minDist = dist;
        closestPt = projection;
        closestT = t;
        closestSegment = i;
      }
    }

    return { point: closestPt, t: closestT, segmentIndex: closestSegment };
  }

  private dot(a: Point3D, b: Point3D): number {
    return a.x * b.x + a.y * b.y + a.z * b.z;
  }

  toArray(): number[][] {
    return this.points.map(p => p.toArray());
  }

  static fromArray(arr: number[][]): Polyline3D {
    return new Polyline3D(arr.map(Point3D.fromArray));
  }
}
```

**Deliverable**: Geometry classes for 3D math operations

### Step 2.3: Create Pipe Component

Create `frontend/src/components/3D/Pipe.tsx`:

```typescript
import { FC, useMemo } from 'react';
import * as THREE from 'three';
import { Point3D } from '../../lib/geometry/Point3D';

interface PipeProps {
  points: Point3D[];
  radius: number;
  color: string;
  onClick?: () => void;
  selected?: boolean;
}

export const Pipe: FC<PipeProps> = ({ points, radius, color, onClick, selected }) => {
  const curve = useMemo(() => {
    const vectors = points.map(p => new THREE.Vector3(p.x, p.y, p.z));
    return new THREE.CatmullRomCurve3(vectors);
  }, [points]);

  const geometry = useMemo(() => {
    return new THREE.TubeGeometry(curve, 64, radius, 8, false);
  }, [curve, radius]);

  return (
    <mesh
      geometry={geometry}
      onClick={onClick}
      onPointerOver={(e) => {
        e.stopPropagation();
        document.body.style.cursor = 'pointer';
      }}
      onPointerOut={() => {
        document.body.style.cursor = 'auto';
      }}
    >
      <meshStandardMaterial
        color={color}
        opacity={selected ? 1 : 0.8}
        transparent
        emissive={selected ? color : '#000000'}
        emissiveIntensity={selected ? 0.3 : 0}
      />
    </mesh>
  );
};
```

**Test**: Render a pipe in the scene with sample points.

### Step 2.4: Create Room Component

Create `frontend/src/components/3D/Room.tsx`:

```typescript
import { FC, useMemo } from 'react';
import * as THREE from 'three';
import { Point3D } from '../../lib/geometry/Point3D';

interface RoomProps {
  boundary: Point3D[];
  height?: number;
  color?: string;
  onClick?: () => void;
}

export const Room: FC<RoomProps> = ({ 
  boundary, 
  height = 2.5, 
  color = '#cccccc',
  onClick 
}) => {
  const shape = useMemo(() => {
    const shape = new THREE.Shape();
    if (boundary.length > 0) {
      shape.moveTo(boundary[0].x, boundary[0].y);
      for (let i = 1; i < boundary.length; i++) {
        shape.lineTo(boundary[i].x, boundary[i].y);
      }
      shape.closePath();
    }
    return shape;
  }, [boundary]);

  const extrudeSettings = useMemo(() => ({
    steps: 1,
    depth: height,
    bevelEnabled: false,
  }), [height]);

  return (
    <mesh onClick={onClick} position={[0, 0, 0]}>
      <extrudeGeometry args={[shape, extrudeSettings]} />
      <meshStandardMaterial
        color={color}
        transparent
        opacity={0.3}
        side={THREE.DoubleSide}
      />
    </mesh>
  );
};
```

**Deliverable**: Components to render pipes and rooms in 3D

---

## PHASE 3: BACKEND API (Week 5-6)

### Step 3.1: Create Database Models

Create `backend/src/models/project.py`:

```python
from sqlalchemy import Column, String, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from .base import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(String)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    settings = Column(JSON, default={})
    corridor_path = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    rooms = relationship("Room", back_populates="project", cascade="all, delete-orphan")
    systems = relationship("System", back_populates="project", cascade="all, delete-orphan")
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "name": self.name,
            "description": self.description,
            "owner_id": str(self.owner_id),
            "settings": self.settings,
            "corridor_path": self.corridor_path,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
```

Create similar models for Room, System, Branch, and ClashResult.

### Step 3.2: Create API Routes

Create `backend/src/api/projects.py`:

```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..models.project import Project
from ..schemas.project import ProjectCreate, ProjectResponse
from ..database import get_db
import uuid

router = APIRouter(prefix="/api/projects", tags=["projects"])

@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """Create a new project"""
    db_project = Project(
        name=project.name,
        description=project.description,
        owner_id=uuid.uuid4(),  # TODO: Get from auth
        settings=project.settings or {},
        corridor_path=project.corridor_path
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project.to_dict()

@router.get("/", response_model=List[ProjectResponse])
def list_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all projects"""
    projects = db.query(Project).offset(skip).limit(limit).all()
    return [p.to_dict() for p in projects]

@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: str, db: Session = Depends(get_db)):
    """Get a specific project"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project.to_dict()

@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: str, 
    project_update: ProjectCreate, 
    db: Session = Depends(get_db)
):
    """Update a project"""
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    db_project.name = project_update.name
    db_project.description = project_update.description
    db_project.settings = project_update.settings or {}
    db_project.corridor_path = project_update.corridor_path
    
    db.commit()
    db.refresh(db_project)
    return db_project.to_dict()

@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: str, db: Session = Depends(get_db)):
    """Delete a project"""
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    db.delete(db_project)
    db.commit()
    return None
```

**Deliverable**: Working CRUD API for projects

### Step 3.3: Create Room Import Endpoint

Create `backend/src/api/rooms.py`:

```python
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import json
from ..models.room import Room
from ..database import get_db
from geoalchemy2.shape import from_shape
from shapely.geometry import Point, Polygon

router = APIRouter(prefix="/api/projects/{project_id}/rooms", tags=["rooms"])

@router.post("/import")
async def import_rooms(
    project_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Import rooms from JSON file"""
    content = await file.read()
    data = json.loads(content)
    
    rooms_data = data.get("rooms", [])
    imported_count = 0
    
    for room_data in rooms_data:
        # Extract centroid
        centroid_coords = room_data.get("centroid", [0, 0, 0])
        centroid_point = Point(centroid_coords[0], centroid_coords[1])
        
        # Extract boundary
        boundary_coords = room_data.get("boundary", [[]])[0]
        if len(boundary_coords) >= 3:
            boundary_polygon = Polygon([(p[0], p[1]) for p in boundary_coords])
        else:
            continue
        
        # Create room
        db_room = Room(
            project_id=project_id,
            room_number=room_data.get("number", ""),
            room_name=room_data.get("name", ""),
            level=room_data.get("level", ""),
            area_m2=room_data.get("area_m2", 0),
            centroid=from_shape(centroid_point, srid=0),
            boundary=from_shape(boundary_polygon, srid=0),
            assigned_systems=room_data.get("systems", []),
            params=room_data.get("params", {})
        )
        
        db.add(db_room)
        imported_count += 1
    
    db.commit()
    
    return {
        "message": f"Successfully imported {imported_count} rooms",
        "count": imported_count
    }

@router.get("/", response_model=List[dict])
def list_rooms(project_id: str, db: Session = Depends(get_db)):
    """List all rooms in a project"""
    rooms = db.query(Room).filter(Room.project_id == project_id).all()
    return [room.to_dict() for room in rooms]
```

**Deliverable**: API endpoint to import room data from JSON

---

## PHASE 4: PORT ALGORITHMS (Week 7-10)

### Step 4.1: Port Polygon Centerline Algorithm

Copy the existing `polygon_centerline.py` to `backend/src/algorithms/polygon_centerline.py`.

No changes needed - it's already platform-independent!

### Step 4.2: Port Clash Detection

Create `backend/src/algorithms/clash_detector.py`:

```python
import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

@dataclass
class PipeSegment:
    """Represents a pipe segment for clash detection"""
    id: str
    system_name: str
    radius: float
    priority: int
    points: List[List[float]]  # List of [x, y, z] points
    
@dataclass
class ClashResult:
    """Represents a detected clash"""
    segment_a_id: str
    segment_b_id: str
    position: List[float]  # [x, y, z]
    overlap: float
    severity: str

class ClashDetector:
    def __init__(self, config: Dict):
        self.cluster_distance = config.get('cluster_distance', 2.0)
        self.overlap_threshold = config.get('overlap_threshold', 0.5)
        self.safety_margin = config.get('safety_margin', 1.0)
        self.sample_distance = config.get('sample_distance', 5.0)
    
    def detect_clashes(self, segments: List[PipeSegment]) -> List[ClashResult]:
        """Main clash detection algorithm"""
        clashes = []
        
        # Check each pair of segments
        for i, seg_a in enumerate(segments):
            for seg_b in segments[i+1:]:
                clash = self._check_segment_pair(seg_a, seg_b)
                if clash:
                    clashes.append(clash)
        
        return clashes
    
    def _check_segment_pair(
        self, 
        seg_a: PipeSegment, 
        seg_b: PipeSegment
    ) -> Optional[ClashResult]:
        """Check if two segments clash"""
        
        # Sample points along segment A
        points_a = self._sample_segment(seg_a.points, self.sample_distance)
        
        for point_a in points_a:
            # Find closest point on segment B
            closest_b = self._closest_point_on_segment(point_a, seg_b.points)
            
            # Calculate distance
            distance = np.linalg.norm(
                np.array(point_a) - np.array(closest_b)
            )
            
            # Check for clash
            required_clearance = seg_a.radius + seg_b.radius + self.safety_margin
            if distance < required_clearance:
                overlap = required_clearance - distance
                
                if overlap > self.overlap_threshold:
                    return ClashResult(
                        segment_a_id=seg_a.id,
                        segment_b_id=seg_b.id,
                        position=point_a,
                        overlap=overlap,
                        severity=self._calculate_severity(overlap)
                    )
        
        return None
    
    def _sample_segment(
        self, 
        points: List[List[float]], 
        distance: float
    ) -> List[List[float]]:
        """Sample points along a polyline at regular intervals"""
        if len(points) < 2:
            return points
        
        sampled = [points[0]]
        accumulated = 0
        
        for i in range(len(points) - 1):
            p1 = np.array(points[i])
            p2 = np.array(points[i + 1])
            segment_length = np.linalg.norm(p2 - p1)
            
            while accumulated + segment_length >= distance:
                # Calculate next sample point
                remaining = distance - accumulated
                t = remaining / segment_length
                sample = p1 + t * (p2 - p1)
                sampled.append(sample.tolist())
                
                # Update for next iteration
                p1 = sample
                segment_length = segment_length - remaining
                accumulated = 0
            
            accumulated += segment_length
        
        sampled.append(points[-1])
        return sampled
    
    def _closest_point_on_segment(
        self, 
        point: List[float], 
        segment_points: List[List[float]]
    ) -> List[float]:
        """Find closest point on a polyline to a test point"""
        min_dist = float('inf')
        closest = segment_points[0]
        
        p = np.array(point)
        
        for i in range(len(segment_points) - 1):
            p1 = np.array(segment_points[i])
            p2 = np.array(segment_points[i + 1])
            
            # Project point onto line segment
            v = p2 - p1
            w = p - p1
            
            c1 = np.dot(w, v)
            c2 = np.dot(v, v)
            
            if c2 == 0:
                projection = p1
            else:
                t = np.clip(c1 / c2, 0, 1)
                projection = p1 + t * v
            
            dist = np.linalg.norm(p - projection)
            if dist < min_dist:
                min_dist = dist
                closest = projection
        
        return closest.tolist()
    
    def _calculate_severity(self, overlap: float) -> str:
        """Calculate clash severity based on overlap"""
        if overlap > 0.2:
            return "high"
        elif overlap > 0.1:
            return "medium"
        else:
            return "low"
```

Create API endpoint `backend/src/api/analysis.py`:

```python
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from ..algorithms.clash_detector import ClashDetector, PipeSegment
from ..models.clash_result import ClashResult
from ..database import get_db
import uuid

router = APIRouter(prefix="/api/projects/{project_id}", tags=["analysis"])

@router.post("/analyze")
async def run_clash_detection(
    project_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Run clash detection analysis"""
    
    # Create job ID
    job_id = str(uuid.uuid4())
    
    # Queue background task
    background_tasks.add_task(
        process_clash_detection,
        project_id,
        job_id,
        db
    )
    
    return {
        "job_id": job_id,
        "status": "processing",
        "message": "Clash detection started"
    }

def process_clash_detection(project_id: str, job_id: str, db: Session):
    """Background task to run clash detection"""
    
    # Load systems from database
    from ..models.system import System
    systems = db.query(System).filter(System.project_id == project_id).all()
    
    # Convert to pipe segments
    segments = []
    for system in systems:
        if system.main_line:
            segments.append(PipeSegment(
                id=str(system.id),
                system_name=system.system_type,
                radius=system.radius,
                priority=system.priority,
                points=system.main_line.get('points', [])
            ))
    
    # Run clash detection
    config = {
        'cluster_distance': 2.0,
        'overlap_threshold': 0.5,
        'safety_margin': 1.0,
        'sample_distance': 5.0
    }
    detector = ClashDetector(config)
    clashes = detector.detect_clashes(segments)
    
    # Save results to database
    for clash in clashes:
        db_clash = ClashResult(
            project_id=project_id,
            system_a_id=clash.segment_a_id,
            system_b_id=clash.segment_b_id,
            position=f"POINT({clash.position[0]} {clash.position[1]} {clash.position[2]})",
            overlap=clash.overlap,
            severity=clash.severity,
            resolved=False
        )
        db.add(db_clash)
    
    db.commit()

@router.get("/clashes")
def get_clash_results(project_id: str, db: Session = Depends(get_db)):
    """Get clash detection results"""
    clashes = db.query(ClashResult).filter(
        ClashResult.project_id == project_id
    ).all()
    
    return {
        "total": len(clashes),
        "clashes": [c.to_dict() for c in clashes]
    }
```

**Deliverable**: Working clash detection API

---

## PHASE 5: INTEGRATE FRONTEND & BACKEND (Week 11-12)

### Step 5.1: Create API Client

Create `frontend/src/lib/api/client.ts`:

```typescript
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Project APIs
export const projectApi = {
  list: () => apiClient.get('/api/projects'),
  get: (id: string) => apiClient.get(`/api/projects/${id}`),
  create: (data: any) => apiClient.post('/api/projects', data),
  update: (id: string, data: any) => apiClient.put(`/api/projects/${id}`, data),
  delete: (id: string) => apiClient.delete(`/api/projects/${id}`),
};

// Room APIs
export const roomApi = {
  list: (projectId: string) => apiClient.get(`/api/projects/${projectId}/rooms`),
  import: (projectId: string, file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    return apiClient.post(`/api/projects/${projectId}/rooms/import`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
};

// Analysis APIs
export const analysisApi = {
  runClashDetection: (projectId: string) =>
    apiClient.post(`/api/projects/${projectId}/analyze`),
  getClashes: (projectId: string) =>
    apiClient.get(`/api/projects/${projectId}/clashes`),
};
```

### Step 5.2: Create State Management

Create `frontend/src/lib/state/store.ts`:

```typescript
import { create } from 'zustand';

interface Room {
  id: string;
  room_number: string;
  room_name: string;
  boundary: number[][];
  centroid: number[];
}

interface System {
  id: string;
  system_type: string;
  radius: number;
  color: string;
  main_line?: { points: number[][] };
}

interface Clash {
  id: string;
  position: number[];
  overlap: number;
  severity: string;
}

interface AppState {
  // Project
  currentProject: any | null;
  setCurrentProject: (project: any) => void;
  
  // Rooms
  rooms: Room[];
  setRooms: (rooms: Room[]) => void;
  
  // Systems
  systems: System[];
  setSystems: (systems: System[]) => void;
  
  // Clashes
  clashes: Clash[];
  setClashes: (clashes: Clash[]) => void;
  
  // UI State
  selectedSystemId: string | null;
  setSelectedSystemId: (id: string | null) => void;
}

export const useStore = create<AppState>((set) => ({
  // Project
  currentProject: null,
  setCurrentProject: (project) => set({ currentProject: project }),
  
  // Rooms
  rooms: [],
  setRooms: (rooms) => set({ rooms }),
  
  // Systems
  systems: [],
  setSystems: (systems) => set({ systems }),
  
  // Clashes
  clashes: [],
  setClashes: (clashes) => set({ clashes }),
  
  // UI State
  selectedSystemId: null,
  setSelectedSystemId: (id) => set({ selectedSystemId: id }),
}));
```

### Step 5.3: Create Main Application Component

Create `frontend/src/components/MainApp.tsx`:

```typescript
import { FC, useEffect } from 'react';
import { Scene } from './3D/Scene';
import { Pipe } from './3D/Pipe';
import { Room } from './3D/Room';
import { useStore } from '../lib/state/store';
import { Point3D } from '../lib/geometry/Point3D';
import { Box, Button, Typography } from '@mui/material';

export const MainApp: FC = () => {
  const { rooms, systems, selectedSystemId, setSelectedSystemId } = useStore();

  return (
    <Box sx={{ display: 'flex', height: '100vh' }}>
      {/* Sidebar */}
      <Box sx={{ width: 300, p: 2, bgcolor: '#f5f5f5', overflow: 'auto' }}>
        <Typography variant="h6" gutterBottom>
          MEP Systems
        </Typography>
        
        {systems.map((system) => (
          <Box
            key={system.id}
            sx={{
              p: 1,
              mb: 1,
              bgcolor: selectedSystemId === system.id ? '#e3f2fd' : 'white',
              border: '1px solid #ddd',
              borderRadius: 1,
              cursor: 'pointer',
            }}
            onClick={() => setSelectedSystemId(system.id)}
          >
            <Typography variant="body1">
              {system.system_type}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              Radius: {system.radius}m
            </Typography>
          </Box>
        ))}
      </Box>

      {/* 3D Viewport */}
      <Box sx={{ flex: 1 }}>
        <Scene>
          {/* Render rooms */}
          {rooms.map((room) => (
            <Room
              key={room.id}
              boundary={room.boundary.map(p => Point3D.fromArray(p))}
              height={2.5}
            />
          ))}

          {/* Render systems */}
          {systems.map((system) => {
            if (!system.main_line?.points) return null;
            
            return (
              <Pipe
                key={system.id}
                points={system.main_line.points.map(p => Point3D.fromArray(p))}
                radius={system.radius}
                color={system.color}
                selected={selectedSystemId === system.id}
                onClick={() => setSelectedSystemId(system.id)}
              />
            );
          })}
        </Scene>
      </Box>
    </Box>
  );
};
```

**Deliverable**: Integrated frontend displaying rooms and systems from backend

---

## PHASE 6: EXPORT & POLISH (Week 13-16)

### Step 6.1: Implement glTF Export

Create `backend/src/services/export_service.py`:

```python
import json
import base64
from typing import List, Dict

class GLTFExporter:
    """Export project to glTF 2.0 format"""
    
    def __init__(self):
        self.nodes = []
        self.meshes = []
        self.buffers = []
        self.buffer_views = []
        self.accessors = []
        self.materials = []
    
    def export_project(self, project, systems, rooms) -> Dict:
        """Export full project to glTF"""
        
        # Export systems as cylinders
        for system in systems:
            if system.main_line and system.main_line.get('points'):
                self._add_pipe(
                    system.main_line['points'],
                    system.radius,
                    system.color
                )
        
        # Export rooms as extruded polygons
        for room in rooms:
            if room.boundary:
                self._add_room(
                    room.boundary,
                    2.5  # height
                )
        
        # Build glTF structure
        gltf = {
            "asset": {
                "version": "2.0",
                "generator": "Morphosis MEP Exporter"
            },
            "scene": 0,
            "scenes": [{"nodes": list(range(len(self.nodes)))}],
            "nodes": self.nodes,
            "meshes": self.meshes,
            "buffers": self.buffers,
            "bufferViews": self.buffer_views,
            "accessors": self.accessors,
            "materials": self.materials
        }
        
        return gltf
    
    def _add_pipe(self, points: List[List[float]], radius: float, color: str):
        """Add a pipe to the glTF scene"""
        # Implementation details...
        pass
    
    def _add_room(self, boundary: List[List[float]], height: float):
        """Add a room to the glTF scene"""
        # Implementation details...
        pass
```

Add export endpoint:

```python
@router.get("/{project_id}/export/gltf")
def export_gltf(project_id: str, db: Session = Depends(get_db)):
    """Export project to glTF format"""
    from ..services.export_service import GLTFExporter
    
    project = db.query(Project).filter(Project.id == project_id).first()
    systems = db.query(System).filter(System.project_id == project_id).all()
    rooms = db.query(Room).filter(Room.project_id == project_id).all()
    
    exporter = GLTFExporter()
    gltf_data = exporter.export_project(project, systems, rooms)
    
    return Response(
        content=json.dumps(gltf_data),
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename={project.name}.gltf"}
    )
```

### Step 6.2: Add Performance Optimizations

Frontend optimizations in `Scene.tsx`:

```typescript
// Add LOD (Level of Detail)
import { useEffect, useMemo } from 'react';

const SimplifiedPipe: FC<PipeProps> = ({ points, radius, color }) => {
  // Use fewer tube segments for distant objects
  const segments = useMemo(() => {
    // Calculate based on camera distance
    return 32; // or fewer for distant pipes
  }, []);
  
  return (
    <mesh>
      <tubeGeometry args={[curve, segments, radius, 8]} />
      <meshStandardMaterial color={color} />
    </mesh>
  );
};

// Add frustum culling (automatic in Three.js)
// Add instancing for repeated geometry
```

Backend optimizations:

```python
# Add caching
from functools import lru_cache

@lru_cache(maxsize=100)
def get_project_cache(project_id: str):
    """Cache project data"""
    # Implementation
    pass

# Add database query optimization
from sqlalchemy.orm import joinedload

def get_project_with_relations(project_id: str, db: Session):
    """Eager load related data"""
    return db.query(Project)\
        .options(
            joinedload(Project.rooms),
            joinedload(Project.systems)
        )\
        .filter(Project.id == project_id)\
        .first()
```

**Deliverable**: Export functionality and performance optimizations

---

## TESTING & DEPLOYMENT

### Testing

```bash
# Frontend tests
cd frontend
npm test

# Backend tests
cd backend
pytest

# E2E tests
npm run test:e2e
```

### Deployment

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  frontend:
    build: ./frontend
    ports:
      - "80:80"
    environment:
      - REACT_APP_API_URL=https://api.morphosis.com

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/morphosis
      - REDIS_URL=redis://redis:6379
    depends_on:
      - db
      - redis

  db:
    image: postgis/postgis:15-3.3
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

Deploy:
```bash
docker-compose -f docker-compose.prod.yml up -d
```

---

## 📚 ADDITIONAL RESOURCES

### Documentation to Read
- Three.js Docs: https://threejs.org/docs/
- React Three Fiber: https://docs.pmnd.rs/react-three-fiber
- FastAPI: https://fastapi.tiangolo.com/
- PostGIS: https://postgis.net/documentation/

### Example Code References
- Three.js Examples: https://threejs.org/examples/
- GitHub: Search for "three.js architecture viewer"

---

## ✅ COMPLETION CHECKLIST

Phase 1: Setup
- [ ] Frontend React app running
- [ ] Backend API running
- [ ] Database created and connected

Phase 2: Core Frontend
- [ ] Basic 3D scene with grid
- [ ] Geometry classes (Point3D, Polyline3D)
- [ ] Pipe component rendering
- [ ] Room component rendering

Phase 3: Backend API
- [ ] Database models created
- [ ] Project CRUD endpoints
- [ ] Room import endpoint
- [ ] Authentication (optional Phase 1)

Phase 4: Algorithms
- [ ] Polygon centerline ported
- [ ] Clash detection ported
- [ ] Branch routing implemented
- [ ] Bend generation logic

Phase 5: Integration
- [ ] API client working
- [ ] State management setup
- [ ] Rooms displayed from backend
- [ ] Systems displayed from backend
- [ ] Clash results displayed

Phase 6: Export & Polish
- [ ] glTF export working
- [ ] DXF export (optional)
- [ ] PDF reports
- [ ] Performance optimized
- [ ] Tests written
- [ ] Documentation complete

---

## 🆘 TROUBLESHOOTING

### Issue: Three.js not rendering
- Check browser console for WebGL errors
- Verify camera position and scene setup
- Add lights to the scene

### Issue: CORS errors
- Configure CORS in FastAPI backend
- Check API URL in frontend .env file

### Issue: Database connection failed
- Verify PostgreSQL is running: `docker ps`
- Check connection string
- Test with: `psql postgresql://...`

### Issue: Clash detection slow
- Add spatial indexing
- Reduce sample_distance parameter
- Use background jobs for large projects

---

## 📞 SUPPORT

For questions during development:
1. Check the comprehensive WEB_MIGRATION_PLAN.md for architectural details
2. Review existing Python code in `/src` directory for algorithm logic
3. Refer to Three.js documentation for 3D visualization questions
4. Check FastAPI docs for backend API patterns

**Good luck building the application!** 🚀
