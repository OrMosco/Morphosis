import { Point3d, Polyline, Vector3d } from '../geometry';
import { SystemItem } from './SystemItem';
import type { RoomData } from '../data/types';

/**
 * Port of branch_builder.py
 * Creates branch lines connecting rooms to MEP system main lines.
 */
export function createBranchLines(
  systems: SystemItem[],
  roomsData: RoomData[]
): Polyline[] {
  const branchLines: Polyline[] = [];
  const tolerance = 0.01;

  for (const room of roomsData) {
    for (const roomSys of room.systems) {
      const mepType = roomSys.type;
      const roomCenter = Point3d.fromArray(roomSys.point);

      // Find matching system
      const system = systems.find((s) => s.name === mepType && s.mainLine);
      if (!system || !system.mainLine) continue;

      const systemZ = system.mainLine.pointAtStart.z;
      const roomZ = roomCenter.z;

      // Project room center to system Z for closest point calculation
      const roomAtSystemZ = new Point3d(roomCenter.x, roomCenter.y, systemZ);

      // Find closest point across main line + existing branches
      const allLines = [system.mainLine, ...system.branchLines];
      let closestDist = Infinity;
      let closestPoint: Point3d | null = null;

      for (const line of allLines) {
        const result = line.closestPoint(roomAtSystemZ);
        if (result.distance < closestDist) {
          closestDist = result.distance;
          closestPoint = result.point;
        }
      }

      if (!closestPoint) continue;

      const mainPoint = closestPoint;
      const hasZDifference = Math.abs(roomZ - systemZ) > tolerance;

      let branchPolyline: Polyline;

      if (hasZDifference) {
        // 3D connection: Room → vertical drop → horizontal to main line
        const p1 = roomCenter;
        const p2 = new Point3d(roomCenter.x, roomCenter.y, systemZ);

        const sameY = Math.abs(p2.y - mainPoint.y) < tolerance;
        const sameX = Math.abs(p2.x - mainPoint.x) < tolerance;

        if (sameY || sameX) {
          branchPolyline = new Polyline([p1, p2, mainPoint]);
        } else {
          const corner = new Point3d(mainPoint.x, p2.y, systemZ);
          branchPolyline = new Polyline([p1, p2, corner, mainPoint]);
        }
      } else {
        // 2D connection (same Z)
        const roomAdj = roomAtSystemZ;
        const sameY = Math.abs(roomAdj.y - mainPoint.y) < tolerance;
        const sameX = Math.abs(roomAdj.x - mainPoint.x) < tolerance;

        if (sameY || sameX) {
          branchPolyline = new Polyline([roomAdj, mainPoint]);
        } else {
          const corner = new Point3d(mainPoint.x, roomAdj.y, roomAdj.z);
          branchPolyline = new Polyline([roomAdj, corner, mainPoint]);
        }
      }

      system.branchLines.push(branchPolyline);
      branchLines.push(branchPolyline);
    }
  }

  return branchLines;
}
