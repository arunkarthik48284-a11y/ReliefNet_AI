from uuid import uuid4
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from app.agents.nodes.fleet_agent import fleet_agent_node
from app.agents.nodes.inventory_agent import inventory_agent_node
from app.agents.nodes.master_coordinator import master_init_node, master_validate_node
from app.agents.nodes.order_agent import order_agent_node
from app.agents.nodes.route_agent import route_agent_node
from app.agents.nodes.weather_agent import weather_agent_node
from app.agents.state import ReliefGraphState


def _check_resources_ready(state: ReliefGraphState) -> str:
    """Conditional edge: proceed to routing if inventory and fleet matched, else validate/escalate."""
    if state.get("inventory_matches") and state.get("fleet_candidates"):
        return "route_agent"
    return "master_validate"


def build_relief_graph():
    """Construct and compile the 6-agent LangGraph StateGraph for ReliefNet AI."""
    builder = StateGraph(ReliefGraphState)

    builder.add_node("master_init", master_init_node)
    builder.add_node("weather_agent", weather_agent_node)
    builder.add_node("inventory_agent", inventory_agent_node)
    builder.add_node("fleet_agent", fleet_agent_node)
    builder.add_node("route_agent", route_agent_node)
    builder.add_node("order_agent", order_agent_node)
    builder.add_node("master_validate", master_validate_node)

    builder.add_edge(START, "master_init")
    builder.add_edge("master_init", "weather_agent")
    builder.add_edge("weather_agent", "inventory_agent")
    builder.add_edge("inventory_agent", "fleet_agent")
    builder.add_conditional_edges(
        "fleet_agent",
        _check_resources_ready,
        {
            "route_agent": "route_agent",
            "master_validate": "master_validate",
        },
    )
    builder.add_edge("route_agent", "order_agent")
    builder.add_edge("order_agent", "master_validate")
    builder.add_edge("master_validate", END)

    checkpointer = MemorySaver()
    return builder.compile(checkpointer=checkpointer)


relief_graph = build_relief_graph()


async def run_coordination_workflow(
    emergency_id: str,
    request_id: str,
    trigger_source: str = "manual_request",
    auto_approve: bool = False,
) -> dict:
    """Execute the full 6-agent LangGraph coordination workflow for a relief request."""
    run_id = str(uuid4())
    initial_state: ReliefGraphState = {
        "run_id": run_id,
        "emergency_id": emergency_id,
        "request_id": request_id,
        "trigger_source": trigger_source,  # type: ignore[typeddict-item]
        "auto_approve": auto_approve,
        "emergency_context": {},
        "shelter_context": {},
        "requested_items": [],
        "urgency": "HIGH",
        "weather_assessment": None,
        "hazard_polygons": [],
        "inventory_matches": [],
        "fleet_candidates": [],
        "route_plans": [],
        "draft_order": None,
        "messages": [],
        "errors": [],
        "retry_count": 0,
        "requires_human_approval": not auto_approve,
        "approval_status": "pending",
        "final_order_id": None,
        "confidence_score": 0.0,
        "ai_rationale": "",
        "status": "running",
    }
    config = {"configurable": {"thread_id": run_id}}
    result = await relief_graph.ainvoke(initial_state, config=config)
    return result
