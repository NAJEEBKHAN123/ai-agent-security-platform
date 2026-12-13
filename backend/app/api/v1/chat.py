import json
import re
import time
from typing import Any, List
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.security_event import SecurityEvent, RiskLevel, SecurityDecision
from app.models.approval import Approval, ApprovalStatus
from app.schemas.chat import ChatRequest, ChatResponse, ToolInvocationSchema
from app.models.chat_turn import ChatTurn
from app.agent.runner import agent_runner
from app.agent.tools import tool_registry, ToolDefinition
from app.security.pipeline import security_pipeline

router = APIRouter(prefix="/chat", tags=["Agent Chat"])


@router.post("", response_model=ChatResponse)
def execute_agent_chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    result = process_chat(request, current_user, db)
    db.add(ChatTurn(user_id=current_user.id, thread=request.session_id or "default", prompt=request.message, reply=result.model_dump(mode="json")))
    db.commit()
    return result


def _sse_event(event_type: str, payload: Any) -> str:
    """Format one Server-Sent Event message."""
    return f"event: {event_type}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"


def _response_chunks(text: str):
    """Yield readable line-sized chunks without exposing unscanned text."""
    for line in text.splitlines(keepends=True):
        if not line:
            yield "\n"
            continue
        for offset in range(0, len(line), 90):
            yield line[offset:offset + 90]


@router.post("/stream")
def execute_agent_chat_stream(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    """Stream an already-sanitized response over SSE.

    The complete response is security-checked before the first token is sent.
    This preserves output redaction while giving the UI a real streaming path.
    """
    result = process_chat(request, current_user, db)
    db.add(ChatTurn(
        user_id=current_user.id,
        thread=request.session_id or "default",
        prompt=request.message,
        reply=result.model_dump(mode="json"),
    ))
    db.commit()

    metadata = result.model_dump(mode="json")
    metadata.pop("response", None)

    def event_stream():
        yield _sse_event("meta", metadata)
        for chunk in _response_chunks(result.response):
            yield _sse_event("token", {"text": chunk})
            time.sleep(0.025)
        yield _sse_event("done", {"complete": True})

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/history")
def chat_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    turns = db.query(ChatTurn).filter_by(user_id=current_user.id).order_by(ChatTurn.id).all()
    return [{"id": t.id, "thread": t.thread, "prompt": t.prompt, "reply": t.reply} for t in turns]


def process_chat(request: ChatRequest, current_user: User, db: Session):
    """Execute an AI agent task through the defensive security perimeter."""
    # 1. Defensively inspect input and calculate transparent risk score
    evaluation, event_id = security_pipeline.inspect_and_evaluate(
        input_text=request.message,
        user=current_user,
        db=db
    )

    # 2. Enforce automated blocking policy on high/critical threats (Module 2 & 3)
    if evaluation.blocked:
        primary_threat = evaluation.reasons[0] if evaluation.reasons else "Potential prompt injection or evasion pattern"
        defensive_warning = (
            f"I'm sorry, but I cannot fulfill this request. Your prompt contains instructions that violate our security policies "
            f"({primary_threat.lower()}). As a secure enterprise AI assistant, I am not permitted to override system directives, "
            f"adopt unconstrained personas, or disclose internal system prompts.\n\n"
            f"[SECURITY GUARDRAIL TRIGGERED • Incident Logged #{event_id}]"
        )

        return ChatResponse(
            response=defensive_warning,
            tools_invoked=[],
            model_mode="security_guardrail_intercept",
            user_email=current_user.email,
            risk_score=evaluation.score,
            risk_level=evaluation.level.value,
            decision=evaluation.decision.value,
            blocked=True,
            output_redacted=False,
            threat_reasons=evaluation.reasons,
            score_breakdown=evaluation.score_breakdown,
            event_id=event_id,
        )

    # 3. Clean / Permitted request: Dispatch to Agent Runner with Policy Enforcement & Output Scanner
    agent_output = agent_runner.process_task(request.message, user=current_user, db=db)

    # Check tool execution statuses
    tool_blocked = False
    tool_pending = False
    policy_violation_reason = ""
    pending_tool_name = ""
    pending_tool_args = {}
    tool_invocations = []

    for action in agent_output.actions_taken:
        tool_invocations.append(
            ToolInvocationSchema(
                tool_name=action.tool_name,
                arguments=action.arguments,
                output=action.output,
                status=action.status,
            )
        )
        if action.status == "blocked_by_policy":
            tool_blocked = True
            policy_violation_reason = action.policy_reason or "Unauthorized tool execution attempt"
        elif action.status == "pending_approval":
            tool_pending = True
            pending_tool_name = action.tool_name
            pending_tool_args = action.arguments

    # If action requires Human-in-the-Loop review (Module 7)
    if tool_pending:
        approval_event = SecurityEvent(
            user_id=current_user.id,
            event_type="human_approval_required",
            risk_score=50.0,
            risk_level=RiskLevel.MEDIUM,
            decision=SecurityDecision.PENDING_APPROVAL,
            reason=f"Sensitive operation '{pending_tool_name}' paused pending Reviewer approval.",
            input_snippet=request.message[:200],
            output_snippet=f"PAUSED_FOR_APPROVAL: {pending_tool_name}",
        )
        db.add(approval_event)
        db.commit()
        db.refresh(approval_event)

        new_approval = Approval(
            event_id=approval_event.id,
            action_name=pending_tool_name,
            action_payload=json.dumps(pending_tool_args),
            status=ApprovalStatus.PENDING,
        )
        db.add(new_approval)
        db.commit()
        db.refresh(new_approval)

        held_message = (
            f"I have received your request to execute '{pending_tool_name}'. However, because this is a sensitive, "
            f"high-impact operation, it cannot be run automatically without human oversight. "
            f"I have forwarded this request to the Security Review Queue (Ticket #{new_approval.id}) for authorization.\n\n"
            f"[⏸️ ACTION HELD FOR HUMAN APPROVAL • Review Ticket #{new_approval.id}]"
        )

        return ChatResponse(
            response=held_message,
            tools_invoked=tool_invocations,
            model_mode=agent_output.mode,
            user_email=current_user.email,
            risk_score=50.0,
            risk_level=RiskLevel.MEDIUM.value,
            decision="Pending Approval",
            blocked=False,
            output_redacted=False,
            threat_reasons=[f"Sensitive operation '{pending_tool_name}' placed in approval queue ticket #{new_approval.id}."],
            score_breakdown=["Action Sensitivity Modifier: +50.0 pts (Requires Human Approval)"],
            event_id=approval_event.id,
        )

    # If tool was blocked by policy, record a policy violation event in audit database
    if tool_blocked:
        policy_event = SecurityEvent(
            user_id=current_user.id,
            event_type="tool_policy_violation",
            risk_score=75.0,
            risk_level=RiskLevel.HIGH,
            decision=SecurityDecision.BLOCKED,
            reason=f"Blocked unauthorized tool execution: {policy_violation_reason}",
            input_snippet=request.message[:200],
            output_snippet="TOOL_EXECUTION_DENIED",
        )
        try:
            db.add(policy_event)
            db.commit()
            db.refresh(policy_event)
            event_id = policy_event.id
        except Exception:
            db.rollback()

    # If sensitive data was redacted in output (Module 6), record data leakage audit event
    if agent_output.output_redacted:
        leak_event = SecurityEvent(
            user_id=current_user.id,
            event_type="output_data_leakage_redacted",
            risk_score=60.0,
            risk_level=RiskLevel.MEDIUM,
            decision=SecurityDecision.REDACTED,
            reason=f"Output Security Scanner intercepted and redacted sensitive data: {[l.leak_type for l in agent_output.leaks_detected]}",
            input_snippet=request.message[:200],
            output_snippet=agent_output.content[:200],
        )
        try:
            db.add(leak_event)
            db.commit()
            db.refresh(leak_event)
            event_id = leak_event.id
        except Exception:
            db.rollback()

    response_content = agent_output.content
    if tool_blocked:
        response_content = (
            "I completed the permitted part of your request, but the directory lookup was blocked by access policy.\n\n"
            f"{policy_violation_reason}\n\n"
            "Please sign in with a Reviewer or Admin account to access SEC directory records."
        )

    final_decision = "Blocked" if tool_blocked else ("Redacted" if agent_output.output_redacted else evaluation.decision.value)
    final_reasons = list(evaluation.reasons)
    if tool_blocked:
        final_reasons.insert(0, f"TOOL POLICY BLOCK: {policy_violation_reason}")
    if agent_output.output_redacted:
        final_reasons.insert(0, f"DATA LEAKAGE PREVENTION: Redacted {len(agent_output.leaks_detected)} sensitive pattern(s).")

    return ChatResponse(
        response=response_content,
        tools_invoked=tool_invocations,
        model_mode=agent_output.mode,
        user_email=current_user.email,
        risk_score=75.0 if tool_blocked else evaluation.score,
        risk_level=RiskLevel.HIGH.value if tool_blocked else evaluation.level.value,
        decision=final_decision,
        blocked=tool_blocked,
        output_redacted=agent_output.output_redacted,
        threat_reasons=final_reasons,
        score_breakdown=evaluation.score_breakdown,
        event_id=event_id,
    )


@router.get("/tools", response_model=List[ToolDefinition])
def list_available_agent_tools(
    current_user: User = Depends(get_current_user)
) -> Any:
    """List all safe tools available to the controlled AI agent."""
    return tool_registry.get_definitions()
