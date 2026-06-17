import React from 'react';
import { Brain, Search, BarChart3, FileText, CheckCircle, Loader2, AlertCircle } from 'lucide-react';
import useAgentStore from '../store/agentStore';

const AGENT_CONFIG = [
  { key: 'Planner', icon: Brain, color: '#6366f1', description: 'Analyzes task and creates execution plan' },
  { key: 'Researcher', icon: Search, color: '#22c55e', description: 'Gathers information from the web' },
  { key: 'Analyst', icon: BarChart3, color: '#f59e0b', description: 'Analyzes data and performs computations' },
  { key: 'Writer', icon: FileText, color: '#ec4899', description: 'Synthesizes findings into final output' },
];

export default function AgentVisualizer() {
  const { agents, currentAgent, status } = useAgentStore();
  const isRunning = status === 'running' || status === 'connecting';

  return (
    <div style={styles.container}>
      <div style={styles.pipeline}>
        {AGENT_CONFIG.map((config, index) => {
          const agent = agents[config.key];
          const Icon = config.icon;
          const isActive = currentAgent === config.key;
          const isCompleted = agent?.status === 'completed';
          const isError = agent?.status === 'error';

          return (
            <React.Fragment key={config.key}>
              <div style={styles.agentCard}>
                <div style={{
                  ...styles.agentIcon,
                  background: isActive ? `${config.color}22` : isCompleted ? `${config.color}22` : '#1e293b',
                  borderColor: isActive ? config.color : isCompleted ? config.color : '#334155',
                  borderWidth: isActive ? '2px' : '1px',
                }}>
                  {isActive ? (
                    <Loader2 size={24} color={config.color} style={{ animation: 'spin 1s linear infinite' }} />
                  ) : isCompleted ? (
                    <CheckCircle size={24} color={config.color} />
                  ) : isError ? (
                    <AlertCircle size={24} color="#ef4444" />
                  ) : (
                    <Icon size={24} color="#64748b" />
                  )}
                </div>
                <div style={styles.agentInfo}>
                  <span style={{
                    ...styles.agentName,
                    color: isActive ? config.color : isCompleted ? config.color : '#94a3b8',
                  }}>
                    {config.key}
                  </span>
                  <span style={styles.agentDesc}>{config.description}</span>
                  <span style={{
                    ...styles.agentStatus,
                    color: isActive ? config.color : isCompleted ? '#22c55e' : isError ? '#ef4444' : '#64748b',
                  }}>
                    {isActive ? 'Running...' : isCompleted ? 'Completed' : isError ? 'Failed' : 'Pending'}
                  </span>
                </div>
              </div>
              {index < AGENT_CONFIG.length - 1 && (
                <div style={styles.arrow}>
                  <div style={{
                    ...styles.arrowLine,
                    background: isCompleted ? 'linear-gradient(to bottom, #22c55e, #334155)' : '#334155',
                  }} />
                  <div style={styles.arrowHead}>▼</div>
                </div>
              )}
            </React.Fragment>
          );
        })}
      </div>

      <style>{`
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
}

const styles = {
  container: {
    padding: '20px',
    background: '#0f172a',
    borderRadius: '12px',
    border: '1px solid #1e293b',
  },
  pipeline: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    gap: '0',
  },
  agentCard: {
    display: 'flex',
    alignItems: 'center',
    gap: '14px',
    padding: '16px',
    width: '100%',
    maxWidth: '360px',
    borderRadius: '10px',
    background: '#1a2332',
    border: '1px solid #1e293b',
    transition: 'all 0.3s ease',
  },
  agentIcon: {
    width: '48px',
    height: '48px',
    borderRadius: '12px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    border: '1px solid',
    transition: 'all 0.3s ease',
  },
  agentInfo: {
    display: 'flex',
    flexDirection: 'column',
    gap: '2px',
  },
  agentName: {
    fontSize: '15px',
    fontWeight: 600,
    transition: 'color 0.3s ease',
  },
  agentDesc: {
    fontSize: '12px',
    color: '#64748b',
  },
  agentStatus: {
    fontSize: '11px',
    fontWeight: 500,
    marginTop: '4px',
  },
  arrow: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    padding: '4px 0',
  },
  arrowLine: {
    width: '2px',
    height: '24px',
  },
  arrowHead: {
    color: '#475569',
    fontSize: '8px',
    marginTop: '-2px',
  },
};
