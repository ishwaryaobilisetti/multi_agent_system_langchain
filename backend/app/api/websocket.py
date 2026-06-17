import json
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_db
from app.models.schema import AgentRun, RunStatus, AgentMessage, MessageRole, ToolCall, FinalResult
from app.agents.orchestrator import run_agent_workflow, _sanitize_state

ws_router = APIRouter()


class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, list[WebSocket]] = {}

    async def connect(self, run_id: str, websocket: WebSocket):
        await websocket.accept()
        if run_id not in self.active_connections:
            self.active_connections[run_id] = []
        self.active_connections[run_id].append(websocket)

    def disconnect(self, run_id: str, websocket: WebSocket):
        if run_id in self.active_connections:
            self.active_connections[run_id] = [ws for ws in self.active_connections[run_id] if ws != websocket]
            if not self.active_connections[run_id]:
                del self.active_connections[run_id]

    async def send_update(self, run_id: str, data: dict):
        if run_id in self.active_connections:
            for ws in self.active_connections[run_id]:
                try:
                    await ws.send_json(data)
                except Exception:
                    pass


manager = ConnectionManager()


async def on_agent_update(run_id: str, data: dict):
    await manager.send_update(run_id, data)


@ws_router.websocket("/ws/{run_id}")
async def agent_websocket(websocket: WebSocket, run_id: str):
    await manager.connect(run_id, websocket)
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            action = msg.get("action", "")

            if action == "start_task":
                task = msg.get("task", "")
                if not task:
                    await websocket.send_json({"type": "error", "message": "Task is required"})
                    continue

                await websocket.send_json({"type": "status", "message": "Task received, starting agents..."})

                async def on_update(data: dict):
                    data["run_id"] = run_id
                    await manager.send_update(run_id, data)

                try:
                    final_state = await run_agent_workflow(
                        task=task,
                        on_update=on_update,
                        run_id=run_id,
                    )

                    await manager.send_update(run_id, {
                        "type": "workflow_complete",
                        "state": _sanitize_state(final_state),
                        "run_id": run_id,
                    })
                except Exception as e:
                    await manager.send_update(run_id, {
                        "type": "workflow_error",
                        "error": str(e),
                        "run_id": run_id,
                    })

            elif action == "ping":
                await websocket.send_json({"type": "pong"})

    except WebSocketDisconnect:
        manager.disconnect(run_id, websocket)
    except Exception:
        manager.disconnect(run_id, websocket)
