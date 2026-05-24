import type { RoomData, CorridorPoint } from './types';

export async function loadRooms(): Promise<RoomData[]> {
  const response = await fetch('/data/rooms_data_floor.json');
  return response.json();
}

export async function loadCorridorPath(): Promise<CorridorPoint[]> {
  const response = await fetch('/data/user_corridor_path.json');
  return response.json();
}
