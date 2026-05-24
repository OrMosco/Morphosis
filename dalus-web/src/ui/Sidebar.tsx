import React from 'react';
import { SystemItem } from '../core/SystemItem';
import type { ClashResult } from '../core/ClashDetector';

interface SidebarProps {
  systems: SystemItem[];
  clashResult: ClashResult | null;
  showClashes: boolean;
  showRooms: boolean;
  viewMode: '3d' | 'top' | 'front';
  onToggleSystem: (name: string) => void;
  onToggleClashes: () => void;
  onToggleRooms: () => void;
  onSetViewMode: (mode: '3d' | 'top' | 'front') => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  systems,
  clashResult,
  showClashes,
  showRooms,
  viewMode,
  onToggleSystem,
  onToggleClashes,
  onToggleRooms,
  onSetViewMode,
}) => {
  return (
    <div style={styles.sidebar}>
      <h2 style={styles.title}>🏗️ Dalus MEP Viewer</h2>
      <p style={styles.subtitle}>POC Web Application</p>

      {/* View Mode */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>📷 View Mode</h3>
        <div style={styles.buttonGroup}>
          {(['3d', 'top', 'front'] as const).map((mode) => (
            <button
              key={mode}
              style={{
                ...styles.viewButton,
                ...(viewMode === mode ? styles.viewButtonActive : {}),
              }}
              onClick={() => onSetViewMode(mode)}
            >
              {mode === '3d' ? '3D' : mode === 'top' ? 'Top' : 'Front'}
            </button>
          ))}
        </div>
      </div>

      {/* Systems */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>⚙️ Systems ({systems.length})</h3>
        {systems.map((system) => (
          <div
            key={system.name}
            style={styles.systemItem}
            onClick={() => onToggleSystem(system.name)}
          >
            <div
              style={{
                ...styles.colorDot,
                backgroundColor: system.color,
                opacity: system.visible ? 1 : 0.3,
              }}
            />
            <span
              style={{
                ...styles.systemName,
                opacity: system.visible ? 1 : 0.4,
                textDecoration: system.visible ? 'none' : 'line-through',
              }}
            >
              {system.name}
            </span>
            <span style={styles.systemInfo}>
              r={system.radius} p={system.priority}
            </span>
          </div>
        ))}
      </div>

      {/* Toggles */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>🔧 Display</h3>
        <label style={styles.toggle}>
          <input
            type="checkbox"
            checked={showRooms}
            onChange={onToggleRooms}
          />
          Show Room Points
        </label>
        <label style={styles.toggle}>
          <input
            type="checkbox"
            checked={showClashes}
            onChange={onToggleClashes}
          />
          Show Clashes
        </label>
      </div>

      {/* Clash Info */}
      {clashResult && (
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>⚠️ Clashes</h3>
          <div style={styles.stat}>
            <span>Total Clashes:</span>
            <span style={styles.statValue}>{clashResult.totalClashes}</span>
          </div>
          <div style={styles.stat}>
            <span>Bends Applied:</span>
            <span style={styles.statValue}>{clashResult.bendsApplied}</span>
          </div>
          <div style={styles.stat}>
            <span>Clusters:</span>
            <span style={styles.statValue}>{clashResult.clusters.length}</span>
          </div>
          {clashResult.clusters.length > 0 && (
            <div style={styles.clashList}>
              {clashResult.clusters.slice(0, 10).map((c, i) => (
                <div key={i} style={styles.clashItem}>
                  <span>{c.systemName}</span>
                  <span style={{ color: c.requiresBend ? '#ff6b6b' : '#888' }}>
                    {c.requiresBend ? 'BEND' : 'OK'}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Footer */}
      <div style={styles.footer}>
        <p>Dalus MEP Web Viewer v0.1</p>
        <p style={{ fontSize: 10 }}>Ported from Rhino/Python</p>
      </div>
    </div>
  );
};

const styles: Record<string, React.CSSProperties> = {
  sidebar: {
    width: 280,
    height: '100%',
    backgroundColor: '#1a1a2e',
    color: '#eee',
    padding: 16,
    overflowY: 'auto',
    display: 'flex',
    flexDirection: 'column',
    gap: 8,
    fontFamily: '-apple-system, sans-serif',
    direction: 'ltr',
    textAlign: 'left',
  },
  title: {
    margin: 0,
    fontSize: 18,
    color: '#fff',
  },
  subtitle: {
    margin: 0,
    fontSize: 12,
    color: '#888',
    marginBottom: 8,
  },
  section: {
    backgroundColor: '#16213e',
    borderRadius: 8,
    padding: 12,
  },
  sectionTitle: {
    margin: '0 0 8px 0',
    fontSize: 14,
    color: '#ccc',
  },
  buttonGroup: {
    display: 'flex',
    gap: 4,
  },
  viewButton: {
    flex: 1,
    padding: '6px 8px',
    border: '1px solid #333',
    borderRadius: 4,
    backgroundColor: '#0f3460',
    color: '#ccc',
    cursor: 'pointer',
    fontSize: 12,
  },
  viewButtonActive: {
    backgroundColor: '#e94560',
    color: '#fff',
    borderColor: '#e94560',
  },
  systemItem: {
    display: 'flex',
    alignItems: 'center',
    gap: 8,
    padding: '4px 0',
    cursor: 'pointer',
    borderBottom: '1px solid #1a1a3e',
  },
  colorDot: {
    width: 12,
    height: 12,
    borderRadius: '50%',
    flexShrink: 0,
  },
  systemName: {
    flex: 1,
    fontSize: 13,
  },
  systemInfo: {
    fontSize: 10,
    color: '#666',
  },
  toggle: {
    display: 'flex',
    alignItems: 'center',
    gap: 8,
    padding: '4px 0',
    cursor: 'pointer',
    fontSize: 13,
  },
  stat: {
    display: 'flex',
    justifyContent: 'space-between',
    padding: '3px 0',
    fontSize: 13,
  },
  statValue: {
    fontWeight: 'bold',
    color: '#e94560',
  },
  clashList: {
    marginTop: 8,
    maxHeight: 150,
    overflowY: 'auto',
  },
  clashItem: {
    display: 'flex',
    justifyContent: 'space-between',
    padding: '2px 4px',
    fontSize: 11,
    borderBottom: '1px solid #1a1a3e',
  },
  footer: {
    marginTop: 'auto',
    paddingTop: 12,
    color: '#555',
    fontSize: 11,
    textAlign: 'center',
  },
};
