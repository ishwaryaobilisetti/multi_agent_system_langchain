import { create } from 'zustand';

const useAgentStore = create((set, get) => ({
  task: '',
  runId: null,
  status: 'idle',
  currentAgent: null,
  agents: {
    Planner: { status: 'pending', message: '' },
    Researcher: { status: 'pending', message: '' },
    Analyst: { status: 'pending', message: '' },
    Writer: { status: 'pending', message: '' },
  },
  messages: [],
  toolCalls: [],
  plan: null,
  researchData: null,
  analysisData: null,
  finalOutput: null,
  errors: [],
  websocket: null,

  setTask: (task) => set({ task }),

  connectWebSocket: (runId) => {
    const ws = new WebSocket(`ws://localhost:8000/ws/${runId}`);

    ws.onopen = () => {
      set({ websocket: ws, status: 'connecting', runId });
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      get().handleWSMessage(data);
    };

    ws.onerror = (err) => {
      set({ status: 'error', errors: [...get().errors, 'WebSocket connection error'] });
    };

    ws.onclose = () => {
      set({ websocket: null });
    };
  },

  handleWSMessage: (data) => {
    const state = get();

    switch (data.type) {
      case 'status':
        set({ status: 'running' });
        break;

      case 'agent_start':
        set({
          currentAgent: data.agent,
          agents: {
            ...state.agents,
            [data.agent]: { ...state.agents[data.agent], status: 'running' },
          },
          status: 'running',
        });
        break;

      case 'agent_complete':
        set({
          agents: {
            ...state.agents,
            [data.agent]: { ...state.agents[data.agent], status: 'completed' },
          },
          currentAgent: null,
          ...(data.state.plan ? { plan: data.state.plan } : {}),
          ...(data.state.research_data ? { researchData: data.state.research_data } : {}),
          ...(data.state.analysis_data ? { analysisData: data.state.analysis_data } : {}),
          messages: data.state.messages || state.messages,
          toolCalls: data.state.tool_calls || state.toolCalls,
        });
        break;

      case 'agent_error':
        set({
          agents: {
            ...state.agents,
            [data.agent]: { ...state.agents[data.agent], status: 'error' },
          },
          errors: [...state.errors, `${data.agent}: ${data.error}`],
        });
        break;

      case 'workflow_complete':
        set({
          status: 'completed',
          currentAgent: null,
          finalOutput: data.state.final_output,
          messages: data.state.messages || state.messages,
          toolCalls: data.state.tool_calls || state.toolCalls,
          errors: data.state.errors || state.errors,
        });
        break;

      case 'workflow_error':
        set({
          status: 'error',
          errors: [...state.errors, data.error],
        });
        break;
    }
  },

  startTask: (task) => {
    const runId = crypto.randomUUID();
    set({
      task,
      runId,
      status: 'idle',
      currentAgent: null,
      agents: {
        Planner: { status: 'pending', message: '' },
        Researcher: { status: 'pending', message: '' },
        Analyst: { status: 'pending', message: '' },
        Writer: { status: 'pending', message: '' },
      },
      messages: [],
      toolCalls: [],
      plan: null,
      researchData: null,
      analysisData: null,
      finalOutput: null,
      errors: [],
    });

    get().connectWebSocket(runId);

    setTimeout(() => {
      const ws = get().websocket;
      if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ action: 'start_task', task }));
      }
    }, 500);
  },

  reset: () => set({
    task: '',
    runId: null,
    status: 'idle',
    currentAgent: null,
    agents: {
      Planner: { status: 'pending', message: '' },
      Researcher: { status: 'pending', message: '' },
      Analyst: { status: 'pending', message: '' },
      Writer: { status: 'pending', message: '' },
    },
    messages: [],
    toolCalls: [],
    plan: null,
    researchData: null,
    analysisData: null,
    finalOutput: null,
    errors: [],
  }),
}));

export default useAgentStore;
