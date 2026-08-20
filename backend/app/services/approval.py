"""Approval service facade retained for a clean API boundary."""

from backend.app.orchestration.engine import workflow_engine

approval_service = workflow_engine
