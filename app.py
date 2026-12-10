import time
from datetime import datetime
import streamlit as st
from src.graph import run_workflow

st.set_page_config(
    page_title="HCloud Innovation — Internal Operations Copilot",
    page_icon="🏢",
    layout="wide",
)

st.title("🏢 HCloud Innovation — Multi-Agent Operations Copilot")
st.caption("Powered by LangGraph, ChromaDB RAG, and AWS EC2 Ollama (llama3.2:1b & nomic-embed-text)")

# Initialize session state
if "agent_state" not in st.session_state:
    st.session_state.agent_state = None
if "review_decision" not in st.session_state:
    st.session_state.review_decision = None
if "latency" not in st.session_state:
    st.session_state.latency = None
if "request_history" not in st.session_state:
    st.session_state.request_history = []

# Sidebar: 5 Required Live Demo Scenarios + Session Request History
with st.sidebar:
    st.header("🎯 5 Required Live Demo Scenarios")
    demo_scenarios = {
        "": "",
        "1. HR Policy (Vacation Entitlement)": "How many vacation days do I get after two years?",
        "2. Finance + HR Cross-Check (Travel Claim)": "Can my travel claim of 420 dollars hotel for 2 nights, 110 dollars meals, and 85 dollars transport be reimbursed?",
        "3. IT Support (Expired Email Password)": "My email password expired and I am locked out.",
        "4. Edge Case: Vague Request (Clarification Loop)": "Help me with my form.",
        "5. Edge Case: Out-of-Scope Policy Gap": "Can the company pay for my pet iguana's dental surgery?",
    }
    selected_label = st.selectbox("Select a live demo scenario:", list(demo_scenarios.keys()))
    selected_sample = demo_scenarios[selected_label]

    st.divider()
    st.header("🕒 Session Request History")
    if st.session_state.request_history:
        for idx, item in enumerate(reversed(st.session_state.request_history), start=1):
            with st.expander(f"#{len(st.session_state.request_history) - idx + 1} [{item['category']}] {item['query'][:32]}..."):
                st.write(f"**Time:** {item['timestamp']}")
                st.write(f"**Query:** {item['query']}")
                st.write(f"**Agent:** {item['agent']}")
                st.write(f"**Latency:** {item['latency']}s")
                st.write(f"**Decision:** {item['decision']}")
        if st.button("Clear History", use_container_width=True):
            st.session_state.request_history = []
            st.rerun()
    else:
        st.caption("No requests submitted yet in this session.")

# Main request input
user_query = st.text_area(
    "Enter your internal HR, Finance, or IT Support request:",
    value=selected_sample,
    height=100,
    placeholder="e.g., How many vacation days do I get after two years?",
)

col1, col2 = st.columns([1, 5])
with col1:
    submit_clicked = st.button("Submit Request", type="primary", use_container_width=True)
with col2:
    if st.button("Reset Current View"):
        st.session_state.agent_state = None
        st.session_state.review_decision = None
        st.session_state.latency = None
        st.rerun()

if submit_clicked and user_query.strip():
    st.session_state.review_decision = None
    with st.spinner("Running LangGraph Multi-Agent Pipeline..."):
        start_time = time.time()
        result = run_workflow(user_request=user_query.strip())
        elapsed = round(time.time() - start_time, 2)
        st.session_state.latency = elapsed
        st.session_state.agent_state = result
        st.session_state.request_history.append(
            {
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "query": user_query.strip(),
                "category": result.get("category", "N/A"),
                "agent": result.get("assigned_agent") or "Supervisor",
                "latency": elapsed,
                "decision": result.get("final_report", {}).get("status", "Pending review"),
            }
        )

state = st.session_state.agent_state

# Clarification flow if request was unclear
if state and state.get("missing_info"):
    st.warning(f"**Clarification Needed:** {state.get('clarification_question')}")
    clarification_reply = st.text_input("Provide additional details so the Supervisor can route your request:")
    if st.button("Submit Clarification") and clarification_reply.strip():
        with st.spinner("Re-routing with clarification..."):
            start_time = time.time()
            updated = run_workflow(
                user_request=clarification_reply.strip(),
                existing_state=state,
            )
            elapsed = round(time.time() - start_time, 2)
            st.session_state.latency = elapsed
            st.session_state.agent_state = updated
            st.session_state.request_history.append(
                {
                    "timestamp": datetime.now().strftime("%H:%M:%S"),
                    "query": f"{state.get('user_request')} -> {clarification_reply.strip()}",
                    "category": updated.get("category", "N/A"),
                    "agent": updated.get("assigned_agent") or "Supervisor",
                    "latency": elapsed,
                    "decision": updated.get("final_report", {}).get("status", "Pending review"),
                }
            )
            st.rerun()

# Display workflow results & Agent Progress Stepper
if state:
    st.divider()
    st.subheader("🔄 Multi-Agent Execution Progress")
    p1, p2, p3, p4 = st.columns(4)
    p1.success(f"1. Supervisor\n\nRouted: **{state.get('category', 'N/A')}**")

    if state.get("missing_info"):
        p2.warning("2. Clarification Loop\n\nAwaiting user input")
        p3.info("3. HR Cross-Check\n\nSkipped")
        p4.warning("4. Human Review\n\nPending clarification")
    else:
        p2.success(f"2. Specialist RAG\n\nActive: **{state.get('assigned_agent') or 'Supervisor'}**")
        if state.get("hr_crosscheck_done"):
            p3.success("3. HR Cross-Check\n\nCompleted (Section 5)")
        else:
            p3.info("3. HR Cross-Check\n\nNot Required")
        final_status = st.session_state.review_decision or state.get("final_report", {}).get("status", "Pending review")
        p4.success(f"4. Consolidation\n\nStatus: **{final_status}**")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Routed Category", state.get("category", "N/A"))
    m2.metric("Final Specialist", state.get("assigned_agent") or "Supervisor")
    m3.metric("HR Cross-Check", "Triggered" if state.get("hr_crosscheck_done") else "Not Needed")
    m4.metric("Response Time", f"{st.session_state.latency}s" if st.session_state.latency else "N/A")

    if state.get("error_message"):
        st.error(f"System Error: {state['error_message']}")

    report = state.get("final_report", {})
    left_col, right_col = st.columns([3, 2])

    with left_col:
        st.subheader("📋 Consolidated Policy Analysis")
        st.markdown(report.get("breakdown", "No analysis available."))

        st.subheader("✅ Recommendation & Status")
        current_status = st.session_state.review_decision or report.get("status", "Pending review")
        st.info(f"**Status:** {current_status}\n\n{report.get('recommendation', '')}")

        if not state.get("missing_info"):
            st.subheader("👤 Human Coordinator Sign-Off")
            b1, b2, b3 = st.columns(3)
            if b1.button("Approve Request", type="primary", use_container_width=True):
                st.session_state.review_decision = "Approved by Human Coordinator"
                if st.session_state.request_history:
                    st.session_state.request_history[-1]["decision"] = st.session_state.review_decision
                st.rerun()
            if b2.button("Reject Request", use_container_width=True):
                st.session_state.review_decision = "Rejected by Human Coordinator"
                if st.session_state.request_history:
                    st.session_state.request_history[-1]["decision"] = st.session_state.review_decision
                st.rerun()
            if b3.button("Escalate to VP / Manager", use_container_width=True):
                st.session_state.review_decision = "Escalated for Executive Exception Review"
                if st.session_state.request_history:
                    st.session_state.request_history[-1]["decision"] = st.session_state.review_decision
                st.rerun()

    with right_col:
        st.subheader("📚 Policy Citations")
        refs = report.get("policy_references", [])
        if refs:
            for ref in refs:
                st.markdown(f"- `{ref}`")
        else:
            st.write("No policy citations attached.")

        st.subheader("🔍 Retrieved RAG Chunks")
        docs = state.get("retrieved_docs", [])
        if docs:
            for idx, doc in enumerate(docs, start=1):
                with st.expander(f"Chunk {idx}: {doc['source']} (p. {doc['page']}) [{doc['department']}]"):
                    st.write(doc["content"])
        else:
            st.write("No chunks retrieved for this step.")
