import { Point3d, Polyline, Vector3d } from '../geometry';
import { SystemItem } from './SystemItem';
import { MEP_SYSTEMS } from './SystemDefinitions';
import { createCorridorPolyline, copyPolylineToPoint, createOffsetCurves } from './CorridorPath';
import { createBranchLines } from './BranchBuilder';
import { detectClashes, type ClashResult } from './ClashDetector';
import type { RoomData, CorridorPoint } from '../data/types';

export interface PipelineResult {
  systems: SystemItem[];
  clashResult: ClashResult | null;
}

/**
 * Main orchestration - port of main.py run()
 */
export function runPipeline(
  roomsData: RoomData[],
  corridorPoints: CorridorPoint[]
): PipelineResult {
  // 1. Load system definitions
  const systems = MEP_SYSTEMS.map((def) => new SystemItem(def));

  // 2. Create base corridor polyline from JSON data
  const baseCorridor = createCorridorPolyline(corridorPoints);
  const corridorStart = baseCorridor.pointAtStart;
  const startPoint = new Point3d(corridorStart.x, corridorStart.y, 0);

  // 3. Configuration (matching main.py)
  const row1Order = [0, 3, 2, 4, 4, 5, 7, 1]; // Reorder indices
  const row1Systems = row1Order.map((i) => systems[i]);

  // 4. Create corridor paths for all row 1 systems
  createCorridorPaths(row1Systems, baseCorridor, startPoint);

  // 5. Create branch lines
  createBranchLines(systems, roomsData);

  // 6. Run clash detection
  const clashResult = detectClashes(systems);

  console.log(`Pipeline complete: ${systems.length} systems, ${clashResult.totalClashes} clashes, ${clashResult.bendsApplied} bends`);

  return { systems, clashResult };
}

/**
 * Generate corridor paths for systems (port of _create_corridor_paths)
 */
function createCorridorPaths(
  systems: SystemItem[],
  baseCorridor: Polyline,
  startPoint: Point3d
): void {
  const offsetDistances: number[] = [];
  let x = startPoint.x;
  let firstMidX: number | null = null;

  for (let i = 0; i < systems.length; i++) {
    const system = systems[i];
    const [width] = system.getSize();
    const midX = x + width / 2;

    if (i === 0) {
      firstMidX = midX;
      const target = new Point3d(midX, startPoint.y, -system.radius);
      system.mainLine = copyPolylineToPoint(baseCorridor, target);
    } else {
      offsetDistances.push(midX - firstMidX!);
    }

    x += width;
  }

  // Create offset curves for systems 2+
  if (offsetDistances.length > 0 && systems[0].mainLine) {
    const offsetCurves = createOffsetCurves(systems[0].mainLine, offsetDistances);

    for (let i = 0; i < offsetCurves.length; i++) {
      const system = systems[i + 1];
      const zDiff = -system.radius - (-systems[0].radius);
      if (Math.abs(zDiff) > 0.001) {
        offsetCurves[i].translate(new Vector3d(0, 0, zDiff));
      }
      system.mainLine = offsetCurves[i];
    }
  }
}
