import time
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

# Sidebar with sample prompts & architecture info
with st.sidebar:
    st.header("Sample Employee Requests")
    sample_prompts = [
        "How many vacation days do I get after two years?",
        "Can my travel claim of 420 dollars hotel for 2 nights, 110 dollars meals, and 85 dollars transport be reimbursed?",
        "My email password expired and I am locked out.",
        "I need to onboard a new contractor next week. What documents are required?",
        "Can I claim a $280 client dinner receipt without an itemized bill?",
        "Help me with my form.",
        "Can the company pay for my pet iguana's dental surgery?",
    ]
    selected_sample = st.selectbox("Pick a sample request (optional):", [""] + sample_prompts)

    st.divider()
    st.subheader("System Architecture")
    st.markdown(
        "- **Supervisor:** Intent classifier & clarification router\n"
        "- **HR Specialist:** `HR_Policy.pdf`\n"
        "- **Finance Specialist:** `Travel_Policy.pdf`, `Expense_Policy.pdf`\n"
        "- **IT Support Specialist:** `IT_Support_Guide.pdf`\n"
        "- **Cross-Check:** Travel claims auto-trigger HR eligibility verification"
    )

# Main request input
default_text = selected_sample if selected_sample else ""
user_query = st.text_area(
    "Enter your internal HR, Finance, or IT Support request:",
    value=default_text,
    height=100,
    placeholder="e.g., How many vacation days do I get after two years?",
)

col1, col2 = st.columns([1, 5])
with col1:
    submit_clicked = st.button("Submit Request", type="primary", use_container_width=True)
with col2:
    if st.button("Reset Session"):
        st.session_state.agent_state = None
        st.session_state.review_decision = None
        st.session_state.latency = None
        st.rerun()

if submit_clicked and user_query.strip():
    st.session_state.review_decision = None
    with st.spinner("Routing request through Supervisor & Specialist Agents..."):
        start_time = time.time()
        result = run_workflow(user_request=user_query.strip())
        st.session_state.latency = round(time.time() - start_time, 2)
        st.session_state.agent_state = result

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
            st.session_state.latency = round(time.time() - start_time, 2)
            st.session_state.agent_state = updated
            st.rerun()

# Display workflow results
if state:
    st.divider()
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

        # Human-in-the-loop approval controls
        if not state.get("missing_info"):
            st.subheader("👤 Human Coordinator Sign-Off")
            b1, b2, b3 = st.columns(3)
            if b1.button("Approve Request", type="primary", use_container_width=True):
                st.session_state.review_decision = "Approved by Human Coordinator"
                st.rerun()
            if b2.button("Reject Request", use_container_width=True):
                st.session_state.review_decision = "Rejected by Human Coordinator"
                st.rerun()
            if b3.button("Escalate to VP / Manager", use_container_width=True):
                st.session_state.review_decision = "Escalated for Executive Exception Review"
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
