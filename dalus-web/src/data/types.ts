/** TypeScript interfaces for data loading */

export interface RoomSystemPoint {
  type: string;
  point: [number, number, number];
}

export interface RoomData {
  room_id: string;
  name: string;
  systems: RoomSystemPoint[];
}

export interface CorridorPoint {
  index: number;
  x: number;
  y: number;
  z: number;
}

export interface SystemDefinition {
  name: string;
  radius: number;
  clearance_left: number;
  clearance_right: number;
  color: string;
  priority: number;
}

export interface ClashRecord {
  pointA: [number, number, number];
  pointB: [number, number, number];
  distance: number;
  overlap: number;
  systemA: string;
  systemB: string;
}

export interface ClashCluster {
  center: [number, number, number];
  maxOverlap: number;
  clashCount: number;
  systemName: string;
  requiresBend: boolean;
}
