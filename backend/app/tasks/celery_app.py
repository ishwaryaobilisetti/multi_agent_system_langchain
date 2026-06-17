import uuid
import asyncio
from datetime import datetime, timezone
from celery import Celery
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.models.schema import AgentRun, RunStatus, AgentMessage, MessageRole, ToolCall, FinalResult
from app.models.state import create_initial_state

celery_app = Celery(
    "agent_tasks",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)

sync_engine = create_engine(settings.DATABASE_URL_SYNC)
SyncSession = sessionmaker(bind=sync_engine)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=5)
def process_task_async(self, run_id: str, task: str):
    session = SyncSession()
    try:
        run = session.query(AgentRun).filter_by(id=uuid.UUID(run_id)).first()
        if not run:
            return {"error": "Run not found"}

        run.status = RunStatus.RUNNING
        run.updated_at = datetime.now(timezone.utc)
        session.commit()

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            from app.agents.orchestrator import run_agent_workflow

            state = create_initial_state(task, run_id)

            async def run_with_logging():
                async def on_update(data: dict):
                    _log_update_to_db(session, run_id, data)

                final_state = await run_agent_workflow(
                    task=task,
                    on_update=on_update,
                    run_id=run_id,
                )
                return final_state

            final_state = loop.run_until_complete(run_with_logging())

            run.status = RunStatus.COMPLETED if final_state["status"] == "completed" else RunStatus.FAILED
            run.final_result = final_state.get("final_output", "")
            run.updated_at = datetime.now(timezone.utc)
            session.commit()

            return {"run_id": run_id, "status": run.status.value}

        finally:
            loop.close()

    except Exception as exc:
        session.rollback()
        try:
            run = session.query(AgentRun).filter_by(id=uuid.UUID(run_id)).first()
            if run:
                run.status = RunStatus.FAILED
                run.updated_at = datetime.now(timezone.utc)
                session.commit()
        except Exception:
            pass
        raise self.retry(exc=exc)

    finally:
        session.close()


def _log_update_to_db(session, run_id: str, data: dict):
    try:
        update_type = data.get("type", "")
        state = data.get("state", {})

        if update_type in ("agent_start", "agent_complete", "agent_error"):
            agent_name = data.get("agent", "unknown")
            msg_type = "start" if "start" in update_type else ("error" if "error" in update_type else "complete")

            message = AgentMessage(
                id=uuid.uuid4(),
                run_id=uuid.UUID(run_id),
                agent_name=agent_name,
                role=MessageRole.AGENT,
                content=state.get("messages", [{}])[-1].get("content", "") if state.get("messages") else "",
                metadata_json={"type": msg_type, "update_type": update_type},
            )
            session.add(message)

        tool_calls = state.get("tool_calls", [])
        if tool_calls:
            tc = tool_calls[-1]
            tool_log = ToolCall(
                id=uuid.uuid4(),
                run_id=uuid.UUID(run_id),
                agent_name=tc.get("agent_name", "unknown"),
                tool_name=tc.get("tool_name", "unknown"),
                input_params=tc.get("input_params", {}),
                output_result=tc.get("output_result", ""),
                error_message=tc.get("error_message", ""),
                duration_ms=tc.get("duration_ms", ""),
            )
            session.add(tool_log)

        session.commit()
    except Exception:
        session.rollback()
