import React, { useState } from 'react';
import { Send, Loader2 } from 'lucide-react';
import useAgentStore from '../store/agentStore';

const EXAMPLE_TASKS = [
  'Research the latest climate change data for 2025 and write a summary report',
  'Compare the populations of the 5 largest cities in the world and calculate the total',
  'Get the weather in London, Tokyo, and New York, then write a travel advisory',
];

export default function QueryInput() {
  const [input, setInput] = useState('');
  const { startTask, status } = useAgentStore();
  const isRunning = status === 'running' || status === 'connecting';

  const handleSubmit = (e) => {
    e.preventDefault();
    if (input.trim() && !isRunning) {
      startTask(input.trim());
    }
  };

  return (
    <div style={styles.container}>
      <h1 style={styles.title}>Multi-Agent AI System</h1>
      <p style={styles.subtitle}>
        Submit a complex task and watch specialized AI agents collaborate to solve it
      </p>

      <form onSubmit={handleSubmit} style={styles.form}>
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Enter your task here..."
          rows={3}
          style={styles.textarea}
          disabled={isRunning}
        />
        <button
          type="submit"
          disabled={!input.trim() || isRunning}
          style={styles.button}
        >
          {isRunning ? (
            <><Loader2 size={18} style={{ animation: 'spin 1s linear infinite' }} /> Processing...</>
          ) : (
            <><Send size={18} /> Execute Task</>
          )}
        </button>
      </form>

      <div style={styles.examples}>
        <p style={styles.examplesLabel}>Example tasks:</p>
        {EXAMPLE_TASKS.map((ex, i) => (
          <button
            key={i}
            onClick={() => setInput(ex)}
            style={styles.exampleBtn}
            disabled={isRunning}
          >
            {ex}
          </button>
        ))}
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
    padding: '24px',
    maxWidth: '800px',
    margin: '0 auto',
  },
  title: {
    fontSize: '28px',
    fontWeight: 700,
    marginBottom: '8px',
    background: 'linear-gradient(135deg, #6366f1, #8b5cf6)',
    WebkitBackgroundClip: 'text',
    WebkitTextFillColor: 'transparent',
  },
  subtitle: {
    color: '#94a3b8',
    fontSize: '14px',
    marginBottom: '20px',
  },
  form: {
    display: 'flex',
    flexDirection: 'column',
    gap: '12px',
  },
  textarea: {
    padding: '14px',
    borderRadius: '10px',
    border: '1px solid #334155',
    background: '#1e293b',
    color: '#e2e8f0',
    fontSize: '14px',
    resize: 'vertical',
    fontFamily: 'inherit',
    outline: 'none',
    transition: 'border-color 0.2s',
  },
  button: {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    gap: '8px',
    padding: '12px 24px',
    borderRadius: '10px',
    border: 'none',
    background: 'linear-gradient(135deg, #6366f1, #8b5cf6)',
    color: 'white',
    fontSize: '15px',
    fontWeight: 600,
    cursor: 'pointer',
    transition: 'opacity 0.2s',
    opacity: 1,
  },
  examples: {
    marginTop: '16px',
    display: 'flex',
    flexDirection: 'column',
    gap: '8px',
  },
  examplesLabel: {
    color: '#64748b',
    fontSize: '12px',
    textTransform: 'uppercase',
    letterSpacing: '1px',
  },
  exampleBtn: {
    padding: '10px 14px',
    borderRadius: '8px',
    border: '1px dashed #334155',
    background: 'transparent',
    color: '#94a3b8',
    fontSize: '13px',
    cursor: 'pointer',
    textAlign: 'left',
    transition: 'all 0.2s',
  },
};
