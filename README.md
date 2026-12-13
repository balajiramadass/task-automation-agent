# Task Automation Agent

An AI agent that manages tasks and notes from plain-English requests, with a
**human approval gate** before any destructive action. Built on the raw Claude
API with native tool calling (no agent framework), plus a UI that shows every
step the agent takes.

![Demo](docs/task-agent-demo.gif)

## What it does

- "Add a high priority task to review the PR tomorrow" → resolves the date, creates the task
- "Show my open tasks and save them as a note" → chains `list_tasks` then `write_note`
- "Delete task 3" → **pauses and asks for approval** before deleting

## Architecture

```mermaid
flowchart TD
    UI[app.py<br/>Streamlit UI] --> RUN[AgentRun<br/>pausable agent loop]
    RUN -->|messages + tool schemas| LLM[llm.py<br/>Claude API]
    LLM -->|tool_use| RUN
    RUN -->|safe tool| TOOLS[tools.py]
    RUN -->|risky tool| GATE{Approval gate}
    GATE -->|approve| TOOLS
    GATE -->|deny| RUN
    TOOLS --> DATA[(tasks.json + notes/)]
    RUN --> LOG[StepLogger]
    LOG --> UI
```

## Key design decisions

- **Pausable agent loop.** Streamlit reruns the script on every click, so a
  blocking `input()` can't work. `AgentRun` stops when approval is needed,
  keeps its state in `st.session_state`, and resumes when a button is clicked.
- **Fail closed.** A risky tool with no approval function is denied, never allowed.
- **Rules in code, not just the prompt.** Duplicate-task checks and the notes
  folder sandbox (`Path(filename).name`) are enforced in the tools themselves.
- **Errors as text.** Tools return "Error: ..." strings, so the model can read
  the problem and recover instead of crashing the loop.
- **Persistent state in a JSON file.** The agent itself is stateless between runs.

## What I learned

- <Your own lessons, for example: the model decides the next tool from the
  conversation and the tool descriptions, so descriptions matter as much as code>
- <A real bug you fixed, for example: a typo in a tool_result key causes a 400 error>

## Run it

```bash
git clone https://github.com/balajiramadass/task-automation-agent.git
cd task-automation-agent
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
# create a .env file containing: ANTHROPIC_API_KEY=your-key
python -m streamlit run task_agent/app.py
```

## Limitations and next steps

- No conversation memory across requests ("delete the first one" doesn't work; use ids)
- Tasks live in a local JSON file; next: SQLite
- Single user, no authentication
- Next: rebuild this flow as a LangGraph state machine with an approval node (Weeks 8-9)