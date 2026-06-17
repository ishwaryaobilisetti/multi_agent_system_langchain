import React from 'react';
import { FileText, Copy, CheckCircle2, AlertCircle } from 'lucide-react';
import useAgentStore from '../store/agentStore';

export default function FinalResult() {
  const { finalOutput, status, errors, plan } = useAgentStore();

  if (status === 'idle' || status === 'connecting') return null;

  if (status === 'running') {
    return (
      <div style={styles.container}>
        <div style={styles.loading}>
          <div style={styles.spinner} />
          <span>Agents are working on your task...</span>
        </div>
        <div style={styles.progressBar}>
          <div style={styles.progressFill} />
        </div>
      </div>
    );
  }

  if (status === 'error') {
    return (
      <div style={styles.container}>
        <div style={styles.errorBox}>
          <AlertCircle size={20} color="#ef4444" />
          <div>
            <h3 style={styles.errorTitle}>Task Failed</h3>
            {errors.map((err, i) => (
              <p key={i} style={styles.errorText}>{err}</p>
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (!finalOutput) return null;

  const handleCopy = () => {
    navigator.clipboard.writeText(finalOutput);
  };

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <div style={styles.headerLeft}>
          <CheckCircle2 size={18} color="#22c55e" />
          <h3 style={styles.title}>Final Result</h3>
        </div>
        <button onClick={handleCopy} style={styles.copyBtn}>
          <Copy size={14} /> Copy
        </button>
      </div>
      <div style={styles.content}>
        <pre style={styles.pre}>{finalOutput}</pre>
      </div>
    </div>
  );
}

const styles = {
  container: {
    background: '#0f172a',
    borderRadius: '12px',
    border: '1px solid #1e293b',
    overflow: 'hidden',
  },
  header: {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    padding: '14px 16px',
    borderBottom: '1px solid #1e293b',
  },
  headerLeft: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
  },
  title: {
    fontSize: '15px',
    fontWeight: 600,
    color: '#e2e8f0',
  },
  copyBtn: {
    display: 'flex',
    alignItems: 'center',
    gap: '6px',
    padding: '6px 12px',
    borderRadius: '6px',
    border: '1px solid #334155',
    background: '#1e293b',
    color: '#94a3b8',
    fontSize: '12px',
    cursor: 'pointer',
    transition: 'all 0.2s',
  },
  content: {
    padding: '16px',
    maxHeight: '500px',
    overflowY: 'auto',
  },
  pre: {
    fontSize: '13px',
    lineHeight: 1.7,
    color: '#e2e8f0',
    whiteSpace: 'pre-wrap',
    wordBreak: 'break-word',
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
    margin: 0,
  },
  loading: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
    padding: '24px',
    color: '#94a3b8',
    fontSize: '14px',
  },
  spinner: {
    width: '20px',
    height: '20px',
    border: '2px solid #334155',
    borderTop: '2px solid #6366f1',
    borderRadius: '50%',
    animation: 'spin 0.8s linear infinite',
  },
  progressBar: {
    height: '3px',
    background: '#1e293b',
    overflow: 'hidden',
  },
  progressFill: {
    height: '100%',
    width: '30%',
    background: 'linear-gradient(90deg, #6366f1, #8b5cf6)',
    borderRadius: '2px',
    animation: 'progress 2s ease-in-out infinite',
  },
  errorBox: {
    display: 'flex',
    gap: '12px',
    padding: '16px',
    background: '#1a2332',
  },
  errorTitle: {
    fontSize: '14px',
    fontWeight: 600,
    color: '#fca5a5',
    marginBottom: '4px',
  },
  errorText: {
    fontSize: '13px',
    color: '#94a3b8',
  },
};
