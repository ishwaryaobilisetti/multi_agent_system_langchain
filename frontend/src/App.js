import React from 'react';
import QueryInput from './components/QueryInput';
import AgentVisualizer from './components/AgentVisualizer';
import ToolCallLog from './components/ToolCallLog';
import FinalResult from './components/FinalResult';
import useAgentStore from './store/agentStore';
import './styles/App.css';

export default function App() {
  const { status, reset } = useAgentStore();
  const hasStarted = status !== 'idle';

  return (
    <div style={styles.app}>
      <div style={styles.background} />
      <div style={styles.content}>
        <QueryInput />

        {hasStarted && (
          <div style={styles.dashboard}>
            <div style={styles.leftPanel}>
              <AgentVisualizer />
            </div>
            <div style={styles.rightPanel}>
              <ToolCallLog />
              <div style={{ marginTop: '16px' }}>
                <FinalResult />
              </div>
              {status === 'completed' || status === 'error' ? (
                <button onClick={reset} style={styles.resetBtn}>
                  Start New Task
                </button>
              ) : null}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

const styles = {
  app: {
    minHeight: '100vh',
    background: '#020617',
    color: '#e2e8f0',
    position: 'relative',
  },
  background: {
    position: 'fixed',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    background: 'radial-gradient(ellipse at 50% 0%, #1e1b4b 0%, transparent 70%)',
    pointerEvents: 'none',
  },
  content: {
    position: 'relative',
    maxWidth: '1200px',
    margin: '0 auto',
    padding: '20px',
  },
  dashboard: {
    display: 'grid',
    gridTemplateColumns: '1fr 1.5fr',
    gap: '20px',
    marginTop: '20px',
  },
  leftPanel: {
    minWidth: 0,
  },
  rightPanel: {
    minWidth: 0,
  },
  resetBtn: {
    display: 'block',
    width: '100%',
    marginTop: '16px',
    padding: '12px',
    borderRadius: '10px',
    border: '1px solid #334155',
    background: '#1e293b',
    color: '#94a3b8',
    fontSize: '14px',
    fontWeight: 500,
    cursor: 'pointer',
    transition: 'all 0.2s',
  },
};
