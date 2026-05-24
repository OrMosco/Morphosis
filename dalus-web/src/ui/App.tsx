import React, { useState, useEffect, useCallback } from 'react';
import { Scene } from '../viewer/Scene';
import { Sidebar } from './Sidebar';
import { loadRooms, loadCorridorPath } from '../data/DataLoader';
import { runPipeline, type PipelineResult } from '../core/Pipeline';
import type { RoomData } from '../data/types';

type ViewMode = '3d' | 'top' | 'front';

export const App: React.FC = () => {
  const [pipelineResult, setPipelineResult] = useState<PipelineResult | null>(null);
  const [rooms, setRooms] = useState<RoomData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [showClashes, setShowClashes] = useState(true);
  const [showRooms, setShowRooms] = useState(true);
  const [viewMode, setViewMode] = useState<ViewMode>('3d');
  const [, forceUpdate] = useState(0);

  useEffect(() => {
    async function init() {
      try {
        setLoading(true);
        const [roomsData, corridorData] = await Promise.all([
          loadRooms(),
          loadCorridorPath(),
        ]);

        setRooms(roomsData);
        const result = runPipeline(roomsData, corridorData);
        setPipelineResult(result);
        setLoading(false);
      } catch (err) {
        console.error('Failed to initialize:', err);
        setError(String(err));
        setLoading(false);
      }
    }
    init();
  }, []);

  const handleToggleSystem = useCallback(
    (name: string) => {
      if (!pipelineResult) return;
      const system = pipelineResult.systems.find((s) => s.name === name);
      if (system) {
        system.visible = !system.visible;
        forceUpdate((n) => n + 1);
      }
    },
    [pipelineResult]
  );

  if (loading) {
    return (
      <div style={styles.loading}>
        <div style={styles.spinner}>⚙️</div>
        <h2>Loading MEP Systems...</h2>
        <p>Computing corridor paths, branches, and clash detection</p>
      </div>
    );
  }

  if (error) {
    return (
      <div style={styles.loading}>
        <h2>❌ Error</h2>
        <p>{error}</p>
      </div>
    );
  }

  if (!pipelineResult) return null;

  return (
    <div style={styles.container}>
      <Sidebar
        systems={pipelineResult.systems}
        clashResult={pipelineResult.clashResult}
        showClashes={showClashes}
        showRooms={showRooms}
        viewMode={viewMode}
        onToggleSystem={handleToggleSystem}
        onToggleClashes={() => setShowClashes((v) => !v)}
        onToggleRooms={() => setShowRooms((v) => !v)}
        onSetViewMode={setViewMode}
      />
      <div style={styles.viewer}>
        <Scene
          systems={pipelineResult.systems}
          clashResult={pipelineResult.clashResult}
          rooms={rooms}
          showClashes={showClashes}
          showRooms={showRooms}
          viewMode={viewMode}
        />
      </div>
    </div>
  );
};

const styles: Record<string, React.CSSProperties> = {
  container: {
    display: 'flex',
    width: '100%',
    height: '100%',
  },
  viewer: {
    flex: 1,
    height: '100%',
    backgroundColor: '#111',
  },
  loading: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    height: '100%',
    backgroundColor: '#1a1a2e',
    color: '#fff',
    gap: 16,
  },
  spinner: {
    fontSize: 48,
    animation: 'spin 2s linear infinite',
  },
};
