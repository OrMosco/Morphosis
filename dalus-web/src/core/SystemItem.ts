import { Point3d, Polyline } from '../geometry';
import type { SystemDefinition } from '../data/types';

/**
 * Represents one MEP system with geometry and properties.
 * Port of system_item.py + SystemItem from main.py
 */
export class SystemItem {
  radius: number;
  clearance_left: number;
  clearance_right: number;
  color: string;
  name: string;
  priority: number;

  // Geometry
  mainLine: Polyline | null = null;
  branchLines: Polyline[] = [];
  visible: boolean = true;

  constructor(def: SystemDefinition) {
    this.radius = def.radius;
    this.clearance_left = def.clearance_left;
    this.clearance_right = def.clearance_right;
    this.color = def.color;
    this.name = def.name;
    this.priority = def.priority;
  }

  getSize(): [number, number] {
    const height = this.radius * 2;
    const width = height + this.clearance_left + this.clearance_right;
    return [width, height];
  }

  getCircleCenter(rectStartX: number, rectStartY: number): Point3d {
    const [width, height] = this.getSize();
    const centerX = rectStartX + width / 2;
    const centerY = rectStartY - height / 2;
    return new Point3d(centerX, centerY, 0);
  }
}
