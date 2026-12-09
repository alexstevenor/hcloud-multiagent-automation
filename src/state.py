from typing import TypedDict, List, Dict, Any


class AgentState(TypedDict, total=False):
    user_request: str
    clarification_response: str
    category: str
    assigned_agent: str
    retrieved_docs: List[Dict[str, Any]]
    agent_findings: List[Dict[str, Any]]
    requires_hr_crosscheck: bool
    hr_crosscheck_done: bool
    missing_info: bool
    needs_human_review: bool
    clarification_question: str
    clarification_count: int
    final_report: Dict[str, Any]
    error_message: str
