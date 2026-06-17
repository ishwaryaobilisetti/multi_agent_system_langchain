import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.database import get_db
from app.models.schema import AgentRun, RunStatus, AgentMessage, MessageRole, ToolCall, FinalResult
from app.agents.orchestrator import run_agent_workflow, _sanitize_state
from app.tasks.celery_app import process_task_async

router = APIRouter(prefix="/api", tags=["agents"])


class TaskRequest(BaseModel):
    task: str


class TaskResponse(BaseModel):
    run_id: str
    status: str
    message: str


@router.post("/tasks", response_model=TaskResponse)
async def create_task(request: TaskRequest, db: AsyncSession = Depends(get_db)):
    if not request.task.strip():
        raise HTTPException(status_code=400, detail="Task cannot be empty")

    run_id = str(uuid.uuid4())
    new_run = AgentRun(
        id=uuid.UUID(run_id),
        task=request.task,
        status=RunStatus.PENDING,
    )
    db.add(new_run)
    await db.commit()

    process_task_async.delay(run_id, request.task)

    return TaskResponse(
        run_id=run_id,
        status="pending",
        message="Task has been queued for processing",
    )


@router.get("/tasks/{run_id}")
async def get_task_status(run_id: str, db: AsyncSession = Depends(get_db)):
    try:
        uid = uuid.UUID(run_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid run_id format")

    result = await db.execute(select(AgentRun).where(AgentRun.id == uid))
    run = result.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail="Task not found")

    messages_result = await db.execute(
        select(AgentMessage).where(AgentMessage.run_id == uid).order_by(AgentMessage.created_at)
    )
    messages = messages_result.scalars().all()

    tools_result = await db.execute(
        select(ToolCall).where(ToolCall.run_id == uid).order_by(ToolCall.created_at)
    )
    tool_calls = tools_result.scalars().all()

    return {
        "run_id": str(run.id),
        "task": run.task,
        "status": run.status.value,
        "created_at": run.created_at.isoformat() if run.created_at else None,
        "updated_at": run.updated_at.isoformat() if run.updated_at else None,
        "final_result": run.final_result,
        "messages": [
            {
                "agent_name": m.agent_name,
                "role": m.role.value,
                "content": m.content,
                "metadata": m.metadata_json,
                "timestamp": m.created_at.isoformat() if m.created_at else None,
            }
            for m in messages
        ],
        "tool_calls": [
            {
                "agent_name": t.agent_name,
                "tool_name": t.tool_name,
                "input_params": t.input_params,
                "output_result": t.output_result,
                "error": t.error_message,
                "duration_ms": t.duration_ms,
            }
            for t in tool_calls
        ],
    }


@router.get("/tasks")
async def list_tasks(limit: int = 10, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(AgentRun).order_by(AgentRun.created_at.desc()).limit(min(limit, 50))
    )
    runs = result.scalars().all()
    return [
        {
            "run_id": str(r.id),
            "task": r.task[:100] + "..." if len(r.task) > 100 else r.task,
            "status": r.status.value,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in runs
    ]


@router.post("/tasks/{run_id}/retry")
async def retry_task(run_id: str, db: AsyncSession = Depends(get_db)):
    try:
        uid = uuid.UUID(run_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid run_id format")

    result = await db.execute(select(AgentRun).where(AgentRun.id == uid))
    run = result.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail="Task not found")

    run.status = RunStatus.PENDING
    await db.commit()

    process_task_async.delay(run_id, run.task)

    return {"run_id": run_id, "status": "pending", "message": "Task has been requeued"}
