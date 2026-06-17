import { useEffect, useRef, useCallback } from 'react';

export function useWebSocket(runId, onMessage) {
  const wsRef = useRef(null);

  useEffect(() => {
    if (!runId) return;

    const ws = new WebSocket(`ws://localhost:8000/ws/${runId}`);
    wsRef.current = ws;

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        onMessage?.(data);
      } catch (e) {
        console.error('WS parse error:', e);
      }
    };

    ws.onerror = () => {
      onMessage?.({ type: 'error', message: 'WebSocket connection failed' });
    };

    return () => {
      ws.close();
      wsRef.current = null;
    };
  }, [runId, onMessage]);

  const send = useCallback((data) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(data));
    }
  }, []);

  return { send };
}
