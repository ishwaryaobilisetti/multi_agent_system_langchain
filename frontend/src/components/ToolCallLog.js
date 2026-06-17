import React from 'react';
import { Wrench, CheckCircle2, XCircle, Clock, Hash } from 'lucide-react';
import useAgentStore from '../store/agentStore';

export default function ToolCallLog() {
  const { toolCalls } = useAgentStore();

  if (!toolCalls || toolCalls.length === 0) {
    return (
      <div style={styles.empty}>
        <Wrench size={20} color="#475569" />
        <p>No tool calls yet</p>
      </div>
    );
  }

  return (
    <div style={styles.container}>
      <h3 style={styles.title}>
        <Wrench size={16} /> Tool Calls ({toolCalls.length})
      </h3>
      <div style={styles.list}>
        {toolCalls.map((tc, i) => (
          <div
            key={i}
            style={{
              ...styles.item,
              borderLeft: `3px solid ${tc.error_message ? '#ef4444' : '#22c55e'}`,
            }}
          >
            <div style={styles.itemHeader}>
              <span style={styles.toolName}>{tc.tool_name}</span>
              <span style={styles.agentLabel}>{tc.agent_name}</span>
              {tc.error_message ? (
                <XCircle size={14} color="#ef4444" />
              ) : (
                <CheckCircle2 size={14} color="#22c55e" />
              )}
            </div>
            <div style={styles.params}>
              <Hash size={12} color="#64748b" />
              <span style={styles.paramText}>{JSON.stringify(tc.input_params)}</span>
            </div>
            {tc.output_result && tc.output_result.length < 500 && (
              <div style={styles.result}>
                <span style={styles.resultLabel}>Result: </span>
                {tc.output_result}
              </div>
            )}
            {tc.error_message && (
              <div style={styles.error}>
                <span style={styles.errorLabel}>Error: </span>
                {tc.error_message}
              </div>
            )}
          </div>
        ))}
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
  title: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    padding: '14px 16px',
    fontSize: '14px',
    fontWeight: 600,
    color: '#e2e8f0',
    borderBottom: '1px solid #1e293b',
  },
  list: {
    maxHeight: '400px',
    overflowY: 'auto',
  },
  item: {
    padding: '12px 16px',
    borderBottom: '1px solid #1e293b',
    marginLeft: '8px',
  },
  itemHeader: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    marginBottom: '6px',
  },
  toolName: {
    fontSize: '13px',
    fontWeight: 600,
    color: '#e2e8f0',
    textTransform: 'capitalize',
  },
  agentLabel: {
    fontSize: '11px',
    color: '#64748b',
    background: '#1e293b',
    padding: '2px 8px',
    borderRadius: '4px',
  },
  params: {
    display: 'flex',
    alignItems: 'center',
    gap: '6px',
    marginBottom: '4px',
  },
  paramText: {
    fontSize: '12px',
    color: '#94a3b8',
    fontFamily: 'monospace',
    wordBreak: 'break-all',
  },
  result: {
    fontSize: '12px',
    color: '#94a3b8',
    marginTop: '4px',
    padding: '6px',
    background: '#1a2332',
    borderRadius: '6px',
  },
  resultLabel: {
    color: '#22c55e',
    fontWeight: 500,
  },
  error: {
    fontSize: '12px',
    color: '#fca5a5',
    marginTop: '4px',
    padding: '6px',
    background: '#1a2332',
    borderRadius: '6px',
  },
  errorLabel: {
    color: '#ef4444',
    fontWeight: 500,
  },
  empty: {
    padding: '40px',
    textAlign: 'center',
    color: '#475569',
    background: '#0f172a',
    borderRadius: '12px',
    border: '1px solid #1e293b',
  },
};
