import React, { useRef, useMemo } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { OrbitControls, Grid, PerspectiveCamera } from '@react-three/drei';
import * as THREE from 'three';
import { PipeRenderer, RoomRenderer } from './PipeRenderer';
import { SystemItem } from '../core/SystemItem';
import type { ClashResult } from '../core/ClashDetector';
import type { RoomData } from '../data/types';

interface SceneProps {
  systems: SystemItem[];
  clashResult: ClashResult | null;
  rooms: RoomData[];
  showClashes: boolean;
  showRooms: boolean;
  viewMode: '3d' | 'top' | 'front';
}

/** Auto-fit camera to scene content */
function CameraController({ viewMode }: { viewMode: '3d' | 'top' | 'front' }) {
  const { camera } = useThree();

  React.useEffect(() => {
    switch (viewMode) {
      case 'top':
        camera.position.set(0, 15, 0);
        camera.lookAt(0, 0, 0);
        break;
      case 'front':
        camera.position.set(0, 0, 15);
        camera.lookAt(0, 0, 0);
        break;
      case '3d':
      default:
        camera.position.set(-5, 5, 8);
        camera.lookAt(-8, -0.2, -18);
        break;
    }
  }, [viewMode, camera]);

  return null;
}

export const Scene: React.FC<SceneProps> = ({
  systems,
  clashResult,
  rooms,
  showClashes,
  showRooms,
  viewMode,
}) => {
  const roomPoints = useMemo(() => {
    const points: { name: string; point: [number, number, number]; type: string }[] = [];
    for (const room of rooms) {
      for (const sys of room.systems) {
        points.push({
          name: room.name,
          point: sys.point,
          type: sys.type,
        });
      }
    }
    return points;
  }, [rooms]);

  return (
    <Canvas
      style={{ width: '100%', height: '100%' }}
      gl={{ antialias: true }}
    >
      <PerspectiveCamera makeDefault position={[-5, 5, 8]} fov={50} />
      <CameraController viewMode={viewMode} />
      <OrbitControls
        enableDamping
        dampingFactor={0.1}
        target={[-8, -0.2, -18]}
      />

      {/* Lighting */}
      <ambientLight intensity={0.5} />
      <directionalLight position={[10, 10, 5]} intensity={0.8} />
      <directionalLight position={[-5, 5, -5]} intensity={0.4} />

      {/* Grid */}
      <gridHelper args={[50, 50, '#444444', '#222222']} position={[0, -2, 0]} />

      {/* MEP Pipes */}
      <PipeRenderer
        systems={systems}
        clashResult={clashResult}
        showClashes={showClashes}
      />

      {/* Room points */}
      <RoomRenderer rooms={roomPoints} visible={showRooms} />
    </Canvas>
  );
};
