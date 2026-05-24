import { Point3d, Polyline, Vector3d } from '../geometry';
import type { CorridorPoint } from '../data/types';

/**
 * Port of corridor_path.py
 * Creates corridor paths (main lines) for MEP systems.
 */

/** Create a polyline from corridor path data */
export function createCorridorPolyline(points: CorridorPoint[]): Polyline {
  const pts = points.map((p) => new Point3d(p.x, p.y, p.z));
  return new Polyline(pts);
}

/** Copy a polyline and translate so its start is at target */
export function copyPolylineToPoint(polyline: Polyline, target: Point3d): Polyline {
  const copy = polyline.clone();
  const start = copy.pointAtStart;
  const translation = target.subtract(start);
  copy.translate(translation);
  return copy;
}

/** Create offset curves at specified distances */
export function createOffsetCurves(baseCurve: Polyline, distances: number[]): Polyline[] {
  return distances.map((d) => baseCurve.offset(d));
}
