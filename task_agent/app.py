import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st
from shared.logger import StepLogger
from shared.agent_loop import AgentRun
from shared.ui import render_log_panel
from task_agent.tools import TOOL_SCHEMAS, TOOL_FUNCTIONS, RISKY_TOOLS,list_tasks
from task_agent.prompt import SYSTEM_PROMPT

st.set_page_config(page_title="Task Automation Agent", layout="wide")
st.title("Task Automation Agent")

if "logger" not in st.session_state:
    st.session_state.logger = StepLogger()
if "messages" not in st.session_state:
    st.session_state.messages = []
if "run" not in st.session_state:
    st.session_state.run = None
if "posted" not in st.session_state:
    st.session_state.posted = True

logger = st.session_state.logger
run = st.session_state.run


def advance(run, decision=None):
    with st.spinner("Working..."):
        try:
            run.advance(decision)
        except Exception as e:
            logger.log("error", str(e))
            run.pending, run.done = None, True
            run.answer = f"Something went wrong: {e}"


# ---------- New question ----------
waiting = run is not None and run.pending is not None
question = st.chat_input("Tell the agent what to do", disabled=waiting)

if question:
    logger.clear()
    st.session_state.messages.append({"role": "user", "content": question})
    run = AgentRun(question, SYSTEM_PROMPT, TOOL_SCHEMAS, TOOL_FUNCTIONS,
                   logger, risky_tools=RISKY_TOOLS)
    st.session_state.run = run
    st.session_state.posted = False
    advance(run)
    st.rerun()

# ---------- Post the final answer once ----------
if run is not None and run.done and not st.session_state.posted:
    st.session_state.messages.append({"role": "assistant", "content": run.answer})
    st.session_state.posted = True

# ---------- Display ----------
col_chat, col_logs = st.columns([3, 2])

with col_chat:
    st.subheader("Chat")
    if not st.session_state.messages:
        st.info("Try: 'Add a high priority task to review the PR tomorrow'")
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    if run is not None and run.pending is not None:
        block = run.pending
        st.warning(f"The agent wants to run **{block['name']}** with {block['input']}")
        c1, c2 = st.columns(2)
        if c1.button("✅ Approve", key="approve"):
            advance(run, True)
            st.rerun()
        if c2.button("❌ Deny", key="deny"):
            advance(run, False)
            st.rerun()

with col_logs:
    render_log_panel(logger)

# ---------- Sidebar: live view of the agent's state ----------
with st.sidebar:
    st.header("Your tasks")
    st.code(list_tasks("all"))