import { Point3d, Polyline, Vector3d } from '../geometry';
import { SystemItem } from './SystemItem';
import type { ClashRecord, ClashCluster } from '../data/types';

/**
 * Port of clash_detector.py (simplified for POC)
 * Detects 3D volumetric clashes between pipe segments and generates bends.
 */

interface PipeSegment {
  id: string;
  systemName: string;
  radius: number;
  priority: number;
  role: 'main' | 'branch';
  points: Point3d[];
}

interface InternalClash {
  segA: PipeSegment;
  segB: PipeSegment;
  pointA: Point3d;
  pointB: Point3d;
  distance: number;
  overlap: number;
  paramA: number;
  paramB: number;
}

interface InternalCluster {
  clashes: InternalClash[];
  center: Point3d;
  maxOverlap: number;
  segment: PipeSegment;
  otherSegment: PipeSegment;
  requiresBend: boolean;
}

export interface ClashResult {
  clashes: ClashRecord[];
  clusters: ClashCluster[];
  totalClashes: number;
  bendsApplied: number;
}

/**
 * Find the closest points between two line segments in 3D.
 */
function closestPointsBetweenSegments(
  a1: Point3d, a2: Point3d,
  b1: Point3d, b2: Point3d
): { pointA: Point3d; pointB: Point3d; distance: number; paramA: number; paramB: number } {
  const d1 = a2.subtract(a1);
  const d2 = b2.subtract(b1);
  const r = a1.subtract(b1);

  const a = d1.dot(d1);
  const e = d2.dot(d2);
  const f = d2.dot(r);

  let s: number, t: number;

  if (a < 1e-10 && e < 1e-10) {
    s = t = 0;
  } else if (a < 1e-10) {
    s = 0;
    t = Math.max(0, Math.min(1, f / e));
  } else {
    const c = d1.dot(r);
    if (e < 1e-10) {
      t = 0;
      s = Math.max(0, Math.min(1, -c / a));
    } else {
      const b_ = d1.dot(d2);
      const denom = a * e - b_ * b_;
      s = denom !== 0 ? Math.max(0, Math.min(1, (b_ * f - c * e) / denom)) : 0;
      t = (b_ * s + f) / e;

      if (t < 0) {
        t = 0;
        s = Math.max(0, Math.min(1, -c / a));
      } else if (t > 1) {
        t = 1;
        s = Math.max(0, Math.min(1, (b_ - c) / a));
      }
    }
  }

  const pointA = new Point3d(a1.x + d1.x * s, a1.y + d1.y * s, a1.z + d1.z * s);
  const pointB = new Point3d(b1.x + d2.x * t, b1.y + d2.y * t, b1.z + d2.z * t);

  return {
    pointA,
    pointB,
    distance: pointA.distanceTo(pointB),
    paramA: s,
    paramB: t,
  };
}

/** Extract pipe segments from systems */
function extractSegments(systems: SystemItem[]): PipeSegment[] {
  const segments: PipeSegment[] = [];

  for (const system of systems) {
    if (system.mainLine) {
      segments.push({
        id: `${system.name}_main`,
        systemName: system.name,
        radius: system.radius,
        priority: system.priority,
        role: 'main',
        points: [...system.mainLine.points],
      });
    }
    system.branchLines.forEach((branch, idx) => {
      segments.push({
        id: `${system.name}_branch_${idx}`,
        systemName: system.name,
        radius: system.radius,
        priority: system.priority,
        role: 'branch',
        points: [...branch.points],
      });
    });
  }

  return segments;
}

/** Detect clashes between pipe segments */
function detectPairClashes(segments: PipeSegment[]): InternalClash[] {
  const clashes: InternalClash[] = [];

  for (let i = 0; i < segments.length; i++) {
    for (let j = i + 1; j < segments.length; j++) {
      const segA = segments[i];
      const segB = segments[j];

      // Skip same-system clashes
      if (segA.systemName === segB.systemName) continue;
      // Skip main-main clashes
      if (segA.role === 'main' && segB.role === 'main') continue;

      // Check each segment pair
      for (let ai = 0; ai < segA.points.length - 1; ai++) {
        for (let bi = 0; bi < segB.points.length - 1; bi++) {
          const result = closestPointsBetweenSegments(
            segA.points[ai], segA.points[ai + 1],
            segB.points[bi], segB.points[bi + 1]
          );

          const threshold = segA.radius + segB.radius;
          if (result.distance < threshold) {
            // Skip branch endpoints (connection points)
            const isEndpointA = result.paramA < 0.01 || result.paramA > 0.99;
            const isEndpointB = result.paramB < 0.01 || result.paramB > 0.99;
            if (isEndpointA && isEndpointB) continue;

            clashes.push({
              segA,
              segB,
              pointA: result.pointA,
              pointB: result.pointB,
              distance: result.distance,
              overlap: threshold - result.distance,
              paramA: (ai + result.paramA) / (segA.points.length - 1),
              paramB: (bi + result.paramB) / (segB.points.length - 1),
            });
          }
        }
      }
    }
  }

  return clashes;
}

/** Cluster nearby clashes on the same segment */
function clusterClashes(clashes: InternalClash[], clusterDistance: number): InternalCluster[] {
  const clusters: InternalCluster[] = [];
  const used = new Set<number>();

  // Group clashes per segment
  const segmentClashes = new Map<string, { clash: InternalClash; idx: number; param: number; seg: PipeSegment; other: PipeSegment }[]>();

  for (let i = 0; i < clashes.length; i++) {
    const c = clashes[i];
    // Add to segA's group
    const keyA = c.segA.id;
    if (!segmentClashes.has(keyA)) segmentClashes.set(keyA, []);
    segmentClashes.get(keyA)!.push({ clash: c, idx: i, param: c.paramA, seg: c.segA, other: c.segB });

    // Add to segB's group
    const keyB = c.segB.id;
    if (!segmentClashes.has(keyB)) segmentClashes.set(keyB, []);
    segmentClashes.get(keyB)!.push({ clash: c, idx: i, param: c.paramB, seg: c.segB, other: c.segA });
  }

  for (const [, items] of segmentClashes) {
    // Sort by parameter
    items.sort((a, b) => a.param - b.param);

    let currentCluster: typeof items = [];
    for (const item of items) {
      if (currentCluster.length === 0) {
        currentCluster.push(item);
      } else {
        const lastParam = currentCluster[currentCluster.length - 1].param;
        if (Math.abs(item.param - lastParam) < clusterDistance) {
          currentCluster.push(item);
        } else {
          // Finalize cluster
          if (currentCluster.length > 0) {
            const center = computeClusterCenter(currentCluster.map((c) => c.clash));
            clusters.push({
              clashes: currentCluster.map((c) => c.clash),
              center,
              maxOverlap: Math.max(...currentCluster.map((c) => c.clash.overlap)),
              segment: currentCluster[0].seg,
              otherSegment: currentCluster[0].other,
              requiresBend: false,
            });
          }
          currentCluster = [item];
        }
      }
    }
    if (currentCluster.length > 0) {
      const center = computeClusterCenter(currentCluster.map((c) => c.clash));
      clusters.push({
        clashes: currentCluster.map((c) => c.clash),
        center,
        maxOverlap: Math.max(...currentCluster.map((c) => c.clash.overlap)),
        segment: currentCluster[0].seg,
        otherSegment: currentCluster[0].other,
        requiresBend: false,
      });
    }
  }

  return clusters;
}

function computeClusterCenter(clashes: InternalClash[]): Point3d {
  let x = 0, y = 0, z = 0;
  for (const c of clashes) {
    x += (c.pointA.x + c.pointB.x) / 2;
    y += (c.pointA.y + c.pointB.y) / 2;
    z += (c.pointA.z + c.pointB.z) / 2;
  }
  const n = clashes.length;
  return new Point3d(x / n, y / n, z / n);
}

/** Apply bend decision logic based on priorities */
function applyBendDecisions(clusters: InternalCluster[]): void {
  for (const cluster of clusters) {
    const seg = cluster.segment;
    const other = cluster.otherSegment;

    // Lower priority bends (higher number = lower priority = must bend)
    if (seg.priority > other.priority) {
      cluster.requiresBend = true;
    } else if (seg.priority === other.priority && seg.role === 'branch') {
      cluster.requiresBend = true;
    } else if (cluster.clashes.length >= 6) {
      cluster.requiresBend = true;
    }
  }
}

/** Apply bends to the original system geometry */
function applyBends(clusters: InternalCluster[], systems: SystemItem[]): number {
  let bendsApplied = 0;

  for (const cluster of clusters) {
    if (!cluster.requiresBend) continue;

    const seg = cluster.segment;
    const system = systems.find((s) => s.name === seg.systemName);
    if (!system) continue;

    // Find the polyline to modify
    let polyline: Polyline | null = null;
    if (seg.role === 'main' && system.mainLine) {
      polyline = system.mainLine;
    } else {
      const branchIdx = parseInt(seg.id.split('_branch_')[1] || '-1');
      if (branchIdx >= 0 && branchIdx < system.branchLines.length) {
        polyline = system.branchLines[branchIdx];
      }
    }

    if (!polyline || polyline.points.length < 2) continue;

    // Calculate bend parameters
    const rSelf = seg.radius;
    const rOther = cluster.otherSegment.radius;
    const dropDepth = 2 * rOther + rSelf;

    // Find entry/exit points along the polyline
    const clashCenter = cluster.center;
    const closest = polyline.closestPoint(clashCenter);
    const t = closest.t;
    const totalLen = polyline.length;

    const entryDist = Math.max(0, t * totalLen - rSelf * 3);
    const exitDist = Math.min(totalLen, t * totalLen + rSelf * 3);

    // Create new points with bend
    const newPoints: Point3d[] = [];
    let cumLen = 0;
    let entryInserted = false;
    let exitInserted = false;

    for (let i = 0; i < polyline.points.length; i++) {
      if (i > 0) {
        const segLen = polyline.points[i - 1].distanceTo(polyline.points[i]);
        const prevCumLen = cumLen;
        cumLen += segLen;

        // Insert entry point
        if (!entryInserted && cumLen >= entryDist) {
          const frac = (entryDist - prevCumLen) / segLen;
          const ep = interpolatePoint(polyline.points[i - 1], polyline.points[i], frac);
          newPoints.push(ep);
          // Insert lowered version
          newPoints.push(new Point3d(ep.x, ep.y, ep.z - dropDepth));
          entryInserted = true;
        }

        // Insert exit point
        if (entryInserted && !exitInserted && cumLen >= exitDist) {
          const frac = (exitDist - prevCumLen) / segLen;
          const ep = interpolatePoint(polyline.points[i - 1], polyline.points[i], frac);
          newPoints.push(new Point3d(ep.x, ep.y, ep.z - dropDepth));
          newPoints.push(ep);
          exitInserted = true;
        }
      }

      // Add original point (lowered if between entry and exit)
      if (entryInserted && !exitInserted) {
        newPoints.push(new Point3d(polyline.points[i].x, polyline.points[i].y, polyline.points[i].z - dropDepth));
      } else {
        newPoints.push(polyline.points[i].clone());
      }
    }

    // Update the polyline
    if (newPoints.length > polyline.points.length) {
      polyline.points = newPoints;
      bendsApplied++;
    }
  }

  return bendsApplied;
}

function interpolatePoint(a: Point3d, b: Point3d, t: number): Point3d {
  return new Point3d(
    a.x + (b.x - a.x) * t,
    a.y + (b.y - a.y) * t,
    a.z + (b.z - a.z) * t
  );
}

/**
 * Main clash detection entry point.
 * Runs 6 phases: extract, detect, cluster, decide, bend, report.
 */
export function detectClashes(
  systems: SystemItem[],
  config: { clusterDistance?: number } = {}
): ClashResult {
  const clusterDistance = config.clusterDistance ?? 2.0;

  // Phase 1: Extract segments
  const segments = extractSegments(systems);

  // Phase 2: Detect clashes
  const clashes = detectPairClashes(segments);

  // Phase 3: Cluster clashes
  const clusters = clusterClashes(clashes, clusterDistance);

  // Phase 4: Bend decisions
  applyBendDecisions(clusters);

  // Phase 5: Apply bends
  const bendsApplied = applyBends(clusters, systems);

  // Format output
  const clashRecords: ClashRecord[] = clashes.map((c) => ({
    pointA: c.pointA.toArray(),
    pointB: c.pointB.toArray(),
    distance: c.distance,
    overlap: c.overlap,
    systemA: c.segA.systemName,
    systemB: c.segB.systemName,
  }));

  const clusterRecords: ClashCluster[] = clusters.map((c) => ({
    center: c.center.toArray(),
    maxOverlap: c.maxOverlap,
    clashCount: c.clashes.length,
    systemName: c.segment.systemName,
    requiresBend: c.requiresBend,
  }));

  return {
    clashes: clashRecords,
    clusters: clusterRecords,
    totalClashes: clashes.length,
    bendsApplied,
  };
}
