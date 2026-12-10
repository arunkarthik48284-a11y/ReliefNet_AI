from operator import add
from typing import Annotated, Any, Literal, Optional, TypedDict


class ReliefGraphState(TypedDict):
    """Shared LangGraph workflow state passed across all 6 ReliefNet AI agents."""

    run_id: str
    emergency_id: str
    request_id: str
    trigger_source: Literal["simulation", "manual_request", "weather_alert"]
    auto_approve: bool

    # Context loaded from DB
    emergency_context: dict[str, Any]
    shelter_context: dict[str, Any]
    requested_items: list[dict[str, Any]]
    urgency: str

    # Specialist Agent Findings
    weather_assessment: Optional[dict[str, Any]]
    hazard_polygons: list[dict[str, Any]]
    inventory_matches: list[dict[str, Any]]
    fleet_candidates: list[dict[str, Any]]
    route_plans: list[dict[str, Any]]
    draft_order: Optional[dict[str, Any]]

    # Audit & Control
    messages: Annotated[list[dict[str, Any]], add]
    errors: Annotated[list[str], add]
    retry_count: int
    requires_human_approval: bool
    approval_status: Literal["pending", "approved", "rejected", "auto_approved"]
    final_order_id: Optional[str]
    confidence_score: float
    ai_rationale: str
    status: Literal["running", "awaiting_approval", "completed", "failed"]
