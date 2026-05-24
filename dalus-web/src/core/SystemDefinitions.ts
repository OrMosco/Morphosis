import type { SystemDefinition } from '../data/types';

/**
 * 9 MEP system definitions - ported from system_definitions.py
 */
export const MEP_SYSTEMS: SystemDefinition[] = [
  {
    name: 'Vent Bath',
    radius: 0.125,
    clearance_left: 0.07,
    clearance_right: 0.025,
    color: '#0000FF',
    priority: 30,
  },
  {
    name: 'Vent Kitchens',
    radius: 0.075,
    clearance_left: 0.00,
    clearance_right: 0.07,
    color: '#FF00FF',
    priority: 10,
  },
  {
    name: 'Drainage HVAC',
    radius: 0.05,
    clearance_left: 0.02,
    clearance_right: 0.02,
    color: '#FFFF00',
    priority: 10,
  },
  {
    name: 'Drainage',
    radius: 0.055,
    clearance_left: 0.02,
    clearance_right: 0.01,
    color: '#00FF00',
    priority: 80,
  },
  {
    name: 'Water',
    radius: 0.02,
    clearance_left: 0.005,
    clearance_right: 0.01,
    color: '#800080',
    priority: 10,
  },
  {
    name: 'Gas',
    radius: 0.02,
    clearance_left: 0.005,
    clearance_right: 0.01,
    color: '#FF0000',
    priority: 10,
  },
  {
    name: 'Sprinklers',
    radius: 0.03,
    clearance_left: 0.01,
    clearance_right: 0.01,
    color: '#FFA500',
    priority: 70,
  },
  {
    name: 'Electrical',
    radius: 0.1,
    clearance_left: 0.025,
    clearance_right: 0.025,
    color: '#00FFFF',
    priority: 80,
  },
  {
    name: 'Communication',
    radius: 0.2,
    clearance_left: 0.1,
    clearance_right: 0.025,
    color: '#8B4513',
    priority: 80,
  },
];
