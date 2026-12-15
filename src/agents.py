from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage

from src.config import OLLAMA_BASE_URL, GEN_MODEL
from src.retriever import get_department_retriever
from src.state import AgentState


def _get_llm() -> ChatOllama:
    return ChatOllama(
        base_url=OLLAMA_BASE_URL,
        model=GEN_MODEL,
        temperature=0,
        num_predict=250,
    )


def _format_context(docs) -> tuple[str, list[dict], list[str]]:
    context_blocks = []
    doc_records = []
    citations = []

    for doc in docs:
        source = doc.metadata.get("source", "Unknown")
        page = doc.metadata.get("page", 1)
        dept = doc.metadata.get("department", "Unknown")
        cite_str = f"{source} (p. {page})"

        if cite_str not in citations:
            citations.append(cite_str)

        doc_records.append(
            {
                "source": source,
                "page": page,
                "department": dept,
                "content": doc.page_content,
            }
        )
        context_blocks.append(f"[{cite_str}]\n{doc.page_content}")

    return "\n\n---\n\n".join(context_blocks), doc_records, citations


def _build_full_query(state: AgentState) -> str:
    req = state.get("user_request", "")
    clarification = state.get("clarification_response", "")
    if clarification:
        return f"{req}\nAdditional employee clarification: {clarification}"
    return req


def _check_policy_found(analysis: str) -> bool:
    lower = analysis.lower()
    not_covered_phrases = (
        "not mentioned",
        "not covered",
        "does not mention",
        "does not cover",
        "no information",
        "no policy",
        "cannot find",
        "not related to",
    )
    return not any(phrase in lower for phrase in not_covered_phrases)


def hr_specialist_node(state: AgentState) -> dict:
    query = _build_full_query(state)
    is_crosscheck = bool(state.get("requires_hr_crosscheck", False))
    retrieval_query = (
        "Full-time employees eligible benefits onboarding staff contractors manager approval"
        if is_crosscheck
        else query
    )

    try:
        retriever = get_department_retriever("HR", k=3)
        docs = retriever.invoke(retrieval_query)
    except Exception as exc:
        return {
            "error_message": f"HR retrieval failed: {exc}",
            "needs_human_review": True,
        }

    if not docs:
        findings = list(state.get("agent_findings", []))
        findings.append(
            {
                "agent": "HR",
                "analysis": "No matching HR policy documents were retrieved.",
                "citations": [],
                "policy_found": False,
            }
        )
        return {
            "assigned_agent": "hr_agent",
            "agent_findings": findings,
            "needs_human_review": True,
            "hr_crosscheck_done": True if is_crosscheck else state.get("hr_crosscheck_done", False),
        }

    context_text, doc_records, citations = _format_context(docs)

    if is_crosscheck:
        system_prompt = (
            "You are the HCloud Innovation HR Policy Specialist performing a cross-department eligibility check. "
            "Summarize relevant employee eligibility, contractor status, and manager approval requirements from the HR Policy excerpts below in 2-3 sentences. "
            "Cite the exact filename and page number from the excerpts (e.g., HCloud Innovation - HR Policy.pdf, p. 1). "
            "Do not invent rules not present in the text."
        )
    else:
        system_prompt = (
            "You are the HCloud Innovation HR Policy Specialist. "
            "Answer the employee's question concisely in 2-4 sentences using ONLY the exact facts and numbers in the HR Policy excerpts. "
            "Cite the exact filename and page number from the excerpts (e.g., HCloud Innovation - HR Policy.pdf, p. 1). "
            "If the topic is not in the excerpts, say the policy does not mention it."
        )

    user_prompt = f"HR Policy Excerpts:\n{context_text}\n\nQuestion: {query}\nConcise answer:"

    try:
        llm = _get_llm()
        response = llm.invoke(
            [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
        )
        analysis = response.content.strip()
    except Exception as exc:
        return {
            "error_message": f"HR model call failed: {exc}",
            "needs_human_review": True,
        }

    policy_found = _check_policy_found(analysis)

    existing_docs = list(state.get("retrieved_docs", []))
    existing_docs.extend(doc_records)

    findings = list(state.get("agent_findings", []))
    findings.append(
        {
            "agent": "HR (Cross-Check)" if is_crosscheck else "HR",
            "analysis": analysis,
            "citations": citations,
            "policy_found": policy_found,
        }
    )

    return {
        "assigned_agent": "hr_agent",
        "retrieved_docs": existing_docs,
        "agent_findings": findings,
        "hr_crosscheck_done": True if is_crosscheck else state.get("hr_crosscheck_done", False),
        "needs_human_review": True if not policy_found else state.get("needs_human_review", False),
    }


def finance_specialist_node(state: AgentState) -> dict:
    query = _build_full_query(state)

    try:
        retriever = get_department_retriever("Finance", k=3)
        docs = retriever.invoke(query)
    except Exception as exc:
        return {
            "error_message": f"Finance retrieval failed: {exc}",
            "needs_human_review": True,
        }

    if not docs:
        findings = list(state.get("agent_findings", []))
        findings.append(
            {
                "agent": "Finance",
                "analysis": "No matching Finance policy documents were retrieved.",
                "citations": [],
                "policy_found": False,
            }
        )
        return {
            "assigned_agent": "finance_agent",
            "agent_findings": findings,
            "needs_human_review": True,
        }

    context_text, doc_records, citations = _format_context(docs)

    system_prompt = (
        "You are the HCloud Innovation Finance Policy Specialist. "
        "Check ONLY the specific expense items mentioned in the user's question against the exact dollar limits in the Travel/Expense Policy excerpts. "
        "Keep your response concise (one bullet per requested item), cite the exact filename and page number, and never invent dollar limits. "
        "If the item is not in the excerpts, say the policy does not mention it."
    )

    user_prompt = f"Finance Policy Excerpts:\n{context_text}\n\nQuestion: {query}\nConcise line-by-line check:"

    try:
        llm = _get_llm()
        response = llm.invoke(
            [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
        )
        analysis = response.content.strip()
    except Exception as exc:
        return {
            "error_message": f"Finance model call failed: {exc}",
            "needs_human_review": True,
        }

    policy_found = _check_policy_found(analysis)

    travel_keywords = ("travel", "trip", "hotel", "flight", "airfare", "mileage", "kilometer", "conference", "lodging")
    needs_hr_check = any(word in query.lower() for word in travel_keywords)

    existing_docs = list(state.get("retrieved_docs", []))
    existing_docs.extend(doc_records)

    findings = list(state.get("agent_findings", []))
    findings.append(
        {
            "agent": "Finance",
            "analysis": analysis,
            "citations": citations,
            "policy_found": policy_found,
        }
    )

    return {
        "assigned_agent": "finance_agent",
        "retrieved_docs": existing_docs,
        "agent_findings": findings,
        "requires_hr_crosscheck": needs_hr_check,
        "needs_human_review": True if not policy_found else state.get("needs_human_review", False),
    }


def it_specialist_node(state: AgentState) -> dict:
    query = _build_full_query(state)

    try:
        retriever = get_department_retriever("IT Support", k=3)
        docs = retriever.invoke(query)
    except Exception as exc:
        return {
            "error_message": f"IT Support retrieval failed: {exc}",
            "needs_human_review": True,
        }

    if not docs:
        findings = list(state.get("agent_findings", []))
        findings.append(
            {
                "agent": "IT Support",
                "analysis": "No matching IT Support Guide excerpts were retrieved.",
                "citations": [],
                "policy_found": False,
            }
        )
        return {
            "assigned_agent": "it_agent",
            "agent_findings": findings,
            "needs_human_review": True,
        }

    context_text, doc_records, citations = _format_context(docs)

    system_prompt = (
        "You are the HCloud Innovation IT Support Specialist. "
        "List ONLY the troubleshooting steps for the user's specific issue from the IT Support Guide excerpts. "
        "Do not include unrelated sections. Cite the exact filename and page number (e.g., HCloud Innovation - IT Support Guide.pdf, p. 1). "
        "If the issue is not in the excerpts, say the guide does not mention it."
    )

    user_prompt = f"IT Support Guide Excerpts:\n{context_text}\n\nQuestion: {query}\nConcise troubleshooting steps:"

    try:
        llm = _get_llm()
        response = llm.invoke(
            [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
        )
        analysis = response.content.strip()
    except Exception as exc:
        return {
            "error_message": f"IT Support model call failed: {exc}",
            "needs_human_review": True,
        }

    policy_found = _check_policy_found(analysis)

    existing_docs = list(state.get("retrieved_docs", []))
    existing_docs.extend(doc_records)

    findings = list(state.get("agent_findings", []))
    findings.append(
        {
            "agent": "IT Support",
            "analysis": analysis,
            "citations": citations,
            "policy_found": policy_found,
        }
    )

    return {
        "assigned_agent": "it_agent",
        "retrieved_docs": existing_docs,
        "agent_findings": findings,
        "needs_human_review": True if not policy_found else state.get("needs_human_review", False),
    }
