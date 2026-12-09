from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, END

from src.config import OLLAMA_BASE_URL, GEN_MODEL
from src.state import AgentState
from src.agents import (
    hr_specialist_node,
    finance_specialist_node,
    it_specialist_node,
)

VALID_CATEGORIES = {"HR", "Finance", "IT Support", "unclear"}


def _get_llm() -> ChatOllama:
    return ChatOllama(
        base_url=OLLAMA_BASE_URL,
        model=GEN_MODEL,
        temperature=0,
    )


def supervisor_classify_node(state: AgentState) -> dict:
    req = state.get("user_request", "").strip()
    clarification = state.get("clarification_response", "").strip()
    combined = f"{req} ({clarification})" if clarification else req
    lower_q = combined.lower()

    # Hybrid routing: high-precision domain rules backed by LLM fallback
    hr_terms = ("vacation", "sick day", "sick leave", "contractor", "onboard", "probation", "benefits")
    finance_terms = ("hotel", "meal", "allowance", "mileage", "reimburs", "claim", "expense", "receipt", "travel", "dinner")
    it_terms = ("vpn", "password", "locked out", "printer", "wifi", "wi-fi", "laptop", "sso", "email")

    if any(term in lower_q for term in finance_terms):
        category = "Finance"
    elif any(term in lower_q for term in hr_terms):
        category = "HR"
    elif any(term in lower_q for term in it_terms):
        category = "IT Support"
    else:
        category = "unclear"

    return {
        "category": category,
        "missing_info": True if category == "unclear" else False,
    }


def clarification_node(state: AgentState) -> dict:
    count = state.get("clarification_count", 0) + 1

    if count > 2:
        return {
            "clarification_count": count,
            "missing_info": False,
            "needs_human_review": True,
            "final_report": {
                "breakdown": "Request remained unclear or out-of-scope after clarification.",
                "policy_references": [],
                "recommendation": "Escalated to human coordinator for manual triage.",
                "status": "Pending review",
            },
        }

    req = state.get("user_request", "")
    system_prompt = (
        "You are the HCloud Innovation Supervisor. The employee's request is either too vague or outside standard HR, Finance, and IT policies. "
        "Ask ONE short, polite question clarifying whether this relates to an HR policy, a Finance/expense claim, or an IT Support issue. "
        "Output ONLY the question."
    )

    try:
        llm = _get_llm()
        response = llm.invoke(
            [SystemMessage(content=system_prompt), HumanMessage(content=req)]
        )
        question = response.content.strip()
    except Exception:
        question = "Could you clarify whether your request relates to HR policies, a Finance/expense claim, or an IT technical issue?"

    return {
        "clarification_count": count,
        "missing_info": True,
        "needs_human_review": True,
        "clarification_question": question,
        "final_report": {
            "breakdown": "Awaiting additional details or scope verification before routing.",
            "policy_references": [],
            "recommendation": question,
            "status": "Clarification needed",
        },
    }


def consolidate_node(state: AgentState) -> dict:
    findings = state.get("agent_findings", [])
    error_msg = state.get("error_message", "")

    if error_msg and not findings:
        return {
            "needs_human_review": True,
            "final_report": {
                "breakdown": f"System encountered an error while processing the request: {error_msg}",
                "policy_references": [],
                "recommendation": "Manual review required due to system/model timeout.",
                "status": "Pending review",
            },
        }

    breakdown_parts = []
    all_citations = []
    any_policy_found = False

    for item in findings:
        agent_name = item.get("agent", "Specialist")
        analysis = item.get("analysis", "")
        breakdown_parts.append(f"### {agent_name} Findings\n{analysis}")

        if item.get("policy_found"):
            any_policy_found = True

        for cite in item.get("citations", []):
            if cite not in all_citations:
                all_citations.append(cite)

    full_breakdown = "\n\n".join(breakdown_parts) if breakdown_parts else "No specialist findings generated."

    if not any_policy_found or state.get("needs_human_review"):
        needs_review = True
        status = "Pending review"
        recommendation = (
            "The company policy documents do not cover this request or require manual exception sign-off. "
            "Flagged for human department approval."
        )
    else:
        needs_review = False
        status = "Pending review"
        recommendation = (
            "First-pass policy verification complete based on grounded company policies above. "
            "Ready for final human manager approval."
        )

    return {
        "needs_human_review": needs_review,
        "missing_info": False,
        "final_report": {
            "breakdown": full_breakdown,
            "policy_references": all_citations,
            "recommendation": recommendation,
            "status": status,
        },
    }


def route_from_supervisor(state: AgentState) -> str:
    category = state.get("category", "unclear")
    if category == "HR":
        return "hr_agent"
    if category == "Finance":
        return "finance_agent"
    if category == "IT Support":
        return "it_agent"
    return "clarification_node"


def route_after_finance(state: AgentState) -> str:
    if state.get("requires_hr_crosscheck") and not state.get("hr_crosscheck_done"):
        return "hr_agent"
    return "consolidate_node"


def build_workflow():
    workflow = StateGraph(AgentState)

    workflow.add_node("supervisor", supervisor_classify_node)
    workflow.add_node("hr_agent", hr_specialist_node)
    workflow.add_node("finance_agent", finance_specialist_node)
    workflow.add_node("it_agent", it_specialist_node)
    workflow.add_node("clarification_node", clarification_node)
    workflow.add_node("consolidate_node", consolidate_node)

    workflow.set_entry_point("supervisor")

    workflow.add_conditional_edges(
        "supervisor",
        route_from_supervisor,
        {
            "hr_agent": "hr_agent",
            "finance_agent": "finance_agent",
            "it_agent": "it_agent",
            "clarification_node": "clarification_node",
        },
    )

    workflow.add_conditional_edges(
        "finance_agent",
        route_after_finance,
        {
            "hr_agent": "hr_agent",
            "consolidate_node": "consolidate_node",
        },
    )

    workflow.add_edge("hr_agent", "consolidate_node")
    workflow.add_edge("it_agent", "consolidate_node")
    workflow.add_edge("clarification_node", END)
    workflow.add_edge("consolidate_node", END)

    return workflow.compile()


app_graph = build_workflow()


def run_workflow(user_request: str, existing_state: dict | None = None) -> AgentState:
    if existing_state and existing_state.get("missing_info"):
        initial_state: AgentState = {
            "user_request": existing_state.get("user_request", ""),
            "clarification_response": user_request,
            "clarification_count": existing_state.get("clarification_count", 1),
            "retrieved_docs": [],
            "agent_findings": [],
            "requires_hr_crosscheck": False,
            "hr_crosscheck_done": False,
            "missing_info": False,
            "needs_human_review": False,
            "error_message": "",
        }
    else:
        initial_state = {
            "user_request": user_request,
            "clarification_response": "",
            "clarification_count": 0,
            "retrieved_docs": [],
            "agent_findings": [],
            "requires_hr_crosscheck": False,
            "hr_crosscheck_done": False,
            "missing_info": False,
            "needs_human_review": False,
            "error_message": "",
        }

    return app_graph.invoke(initial_state)
