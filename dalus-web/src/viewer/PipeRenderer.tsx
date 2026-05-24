import React, { useRef, useMemo } from 'react';
import * as THREE from 'three';
import { SystemItem } from '../core/SystemItem';
import type { ClashResult } from '../core/ClashDetector';

interface PipeRendererProps {
  systems: SystemItem[];
  clashResult: ClashResult | null;
  showClashes: boolean;
}

/** Create a tube geometry from polyline points */
function createTubeFromPoints(
  points: [number, number, number][],
  radius: number,
  color: string,
  opacity: number = 1
): THREE.Mesh {
  if (points.length < 2) {
    return new THREE.Mesh();
  }

  const vectors = points.map((p) => new THREE.Vector3(p[0], p[2], -p[1])); // Y-up conversion
  const curve = new THREE.CatmullRomCurve3(vectors, false, 'catmullrom', 0);

  // Use enough segments for smooth curves
  const segments = Math.max(points.length * 4, 16);
  const geometry = new THREE.TubeGeometry(curve, segments, radius, 8, false);
  const material = new THREE.MeshPhongMaterial({
    color: new THREE.Color(color),
    transparent: opacity < 1,
    opacity,
    shininess: 60,
  });

  return new THREE.Mesh(geometry, material);
}

/** Renders all pipe geometries for systems */
export const PipeRenderer: React.FC<PipeRendererProps> = ({
  systems,
  clashResult,
  showClashes,
}) => {
  const groupRef = useRef<THREE.Group>(null);

  const meshes = useMemo(() => {
    const result: React.ReactElement[] = [];
    let keyIdx = 0;

    for (const system of systems) {
      if (!system.visible) continue;

      // Render main line
      if (system.mainLine) {
        const pts = system.mainLine.points.map(
          (p) => [p.x, p.y, p.z] as [number, number, number]
        );
        if (pts.length >= 2) {
          result.push(
            <primitive
              key={`main-${keyIdx++}`}
              object={createTubeFromPoints(pts, system.radius, system.color)}
            />
          );
        }
      }

      // Render branch lines
      for (const branch of system.branchLines) {
        const pts = branch.points.map(
          (p) => [p.x, p.y, p.z] as [number, number, number]
        );
        if (pts.length >= 2) {
          result.push(
            <primitive
              key={`branch-${keyIdx++}`}
              object={createTubeFromPoints(pts, system.radius * 0.7, system.color, 0.85)}
            />
          );
        }
      }
    }

    return result;
  }, [systems]);

  const clashSpheres = useMemo(() => {
    if (!showClashes || !clashResult) return [];

    return clashResult.clashes.map((clash, idx) => {
      const midX = (clash.pointA[0] + clash.pointB[0]) / 2;
      const midY = (clash.pointA[1] + clash.pointB[1]) / 2;
      const midZ = (clash.pointA[2] + clash.pointB[2]) / 2;

      return (
        <mesh key={`clash-${idx}`} position={[midX, midZ, -midY]}>
          <sphereGeometry args={[0.05, 12, 12]} />
          <meshPhongMaterial color="red" transparent opacity={0.7} />
        </mesh>
      );
    });
  }, [clashResult, showClashes]);

  return (
    <group ref={groupRef}>
      {meshes}
      {clashSpheres}
    </group>
  );
};

/** Renders room connection points */
export const RoomRenderer: React.FC<{
  rooms: { name: string; point: [number, number, number]; type: string }[];
  visible: boolean;
}> = ({ rooms, visible }) => {
  if (!visible) return null;

  return (
    <group>
      {rooms.map((room, idx) => (
        <mesh
          key={idx}
          position={[room.point[0], room.point[2], -room.point[1]]}
        >
          <sphereGeometry args={[0.04, 8, 8]} />
          <meshPhongMaterial color="#ffffff" />
        </mesh>
      ))}
    </group>
  );
};
