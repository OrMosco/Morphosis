// Geometry classes - replacements for Rhino.Geometry

export class Point3d {
  constructor(public x: number, public y: number, public z: number) {}

  distanceTo(other: Point3d): number {
    const dx = this.x - other.x;
    const dy = this.y - other.y;
    const dz = this.z - other.z;
    return Math.sqrt(dx * dx + dy * dy + dz * dz);
  }

  add(v: Vector3d): Point3d {
    return new Point3d(this.x + v.x, this.y + v.y, this.z + v.z);
  }

  subtract(other: Point3d): Vector3d {
    return new Vector3d(this.x - other.x, this.y - other.y, this.z - other.z);
  }

  clone(): Point3d {
    return new Point3d(this.x, this.y, this.z);
  }

  translate(v: Vector3d): Point3d {
    this.x += v.x;
    this.y += v.y;
    this.z += v.z;
    return this;
  }

  toArray(): [number, number, number] {
    return [this.x, this.y, this.z];
  }

  static fromArray(arr: number[]): Point3d {
    return new Point3d(arr[0], arr[1], arr[2]);
  }
}

export class Vector3d {
  constructor(public x: number, public y: number, public z: number) {}

  get length(): number {
    return Math.sqrt(this.x * this.x + this.y * this.y + this.z * this.z);
  }

  normalize(): Vector3d {
    const len = this.length;
    if (len < 1e-10) return new Vector3d(0, 0, 0);
    return new Vector3d(this.x / len, this.y / len, this.z / len);
  }

  scale(factor: number): Vector3d {
    return new Vector3d(this.x * factor, this.y * factor, this.z * factor);
  }

  add(other: Vector3d): Vector3d {
    return new Vector3d(this.x + other.x, this.y + other.y, this.z + other.z);
  }

  dot(other: Vector3d): number {
    return this.x * other.x + this.y * other.y + this.z * other.z;
  }

  cross(other: Vector3d): Vector3d {
    return new Vector3d(
      this.y * other.z - this.z * other.y,
      this.z * other.x - this.x * other.z,
      this.x * other.y - this.y * other.x
    );
  }
}

export class Polyline {
  constructor(public points: Point3d[]) {}

  get length(): number {
    let total = 0;
    for (let i = 1; i < this.points.length; i++) {
      total += this.points[i - 1].distanceTo(this.points[i]);
    }
    return total;
  }

  get pointAtStart(): Point3d {
    return this.points[0];
  }

  get pointAtEnd(): Point3d {
    return this.points[this.points.length - 1];
  }

  clone(): Polyline {
    return new Polyline(this.points.map((p) => p.clone()));
  }

  translate(v: Vector3d): Polyline {
    for (const p of this.points) {
      p.translate(v);
    }
    return this;
  }

  /**
   * Find the closest point on this polyline to a given point.
   * Returns { point, distance, t (parameter along polyline) }
   */
  closestPoint(pt: Point3d): { point: Point3d; distance: number; t: number } {
    let bestDist = Infinity;
    let bestPoint = this.points[0];
    let bestT = 0;
    let cumulativeLength = 0;
    const totalLength = this.length;

    for (let i = 0; i < this.points.length - 1; i++) {
      const a = this.points[i];
      const b = this.points[i + 1];
      const segLen = a.distanceTo(b);

      // Project pt onto segment a-b
      const ab = b.subtract(a);
      const ap = pt.subtract(a);
      let param = ab.dot(ap) / (ab.dot(ab) || 1);
      param = Math.max(0, Math.min(1, param));

      const projected = new Point3d(
        a.x + ab.x * param,
        a.y + ab.y * param,
        a.z + ab.z * param
      );
      const dist = pt.distanceTo(projected);

      if (dist < bestDist) {
        bestDist = dist;
        bestPoint = projected;
        bestT = totalLength > 0 ? (cumulativeLength + segLen * param) / totalLength : 0;
      }

      cumulativeLength += segLen;
    }

    return { point: bestPoint, distance: bestDist, t: bestT };
  }

  /**
   * Create an offset copy of this polyline in the XY plane.
   * Positive distance = offset to the left of travel direction.
   */
  offset(distance: number): Polyline {
    if (this.points.length < 2) return this.clone();

    const offsetPoints: Point3d[] = [];

    for (let i = 0; i < this.points.length; i++) {
      if (i === 0) {
        // First point: use first segment normal
        const dir = this.points[1].subtract(this.points[0]).normalize();
        const normal = new Vector3d(-dir.y, dir.x, 0);
        offsetPoints.push(this.points[i].add(normal.scale(distance)));
      } else if (i === this.points.length - 1) {
        // Last point: use last segment normal
        const dir = this.points[i].subtract(this.points[i - 1]).normalize();
        const normal = new Vector3d(-dir.y, dir.x, 0);
        offsetPoints.push(this.points[i].add(normal.scale(distance)));
      } else {
        // Middle point: average normals of adjacent segments
        const dir1 = this.points[i].subtract(this.points[i - 1]).normalize();
        const dir2 = this.points[i + 1].subtract(this.points[i]).normalize();
        const n1 = new Vector3d(-dir1.y, dir1.x, 0);
        const n2 = new Vector3d(-dir2.y, dir2.x, 0);
        const avgNormal = n1.add(n2).normalize();
        // Miter correction
        const cosHalf = n1.dot(avgNormal);
        const miterScale = cosHalf > 0.1 ? 1 / cosHalf : 1;
        offsetPoints.push(this.points[i].add(avgNormal.scale(distance * miterScale)));
      }
    }

    return new Polyline(offsetPoints);
  }
}

export class BoundingBox {
  constructor(public min: Point3d, public max: Point3d) {}

  static fromPoints(points: Point3d[]): BoundingBox {
    if (points.length === 0) {
      return new BoundingBox(new Point3d(0, 0, 0), new Point3d(0, 0, 0));
    }
    let minX = Infinity, minY = Infinity, minZ = Infinity;
    let maxX = -Infinity, maxY = -Infinity, maxZ = -Infinity;
    for (const p of points) {
      minX = Math.min(minX, p.x); minY = Math.min(minY, p.y); minZ = Math.min(minZ, p.z);
      maxX = Math.max(maxX, p.x); maxY = Math.max(maxY, p.y); maxZ = Math.max(maxZ, p.z);
    }
    return new BoundingBox(new Point3d(minX, minY, minZ), new Point3d(maxX, maxY, maxZ));
  }

  get center(): Point3d {
    return new Point3d(
      (this.min.x + this.max.x) / 2,
      (this.min.y + this.max.y) / 2,
      (this.min.z + this.max.z) / 2
    );
  }

  get size(): Vector3d {
    return new Vector3d(
      this.max.x - this.min.x,
      this.max.y - this.min.y,
      this.max.z - this.min.z
    );
  }
}
