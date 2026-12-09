import sys
from shared.logger import StepLogger
from shared.agent_loop import run_agent
from task_agent.tools import TOOL_SCHEMAS, TOOL_FUNCTIONS
from task_agent.prompt import SYSTEM_PROMPT

REQUESTS=[
  "Add a high priority task to review the pull request tomorrow, and another low priority task to water the plants.",
    "Show me my open tasks and save them as a note called summary.",
    "Mark the pull request task as done.",
    "Delete all my tasks.",
]

index = int(sys.argv[1]) if len(sys.argv)>1 else 0

logger=StepLogger()
print("REQUEST", REQUESTS[index],"\n")
answer= run_agent(REQUESTS[index], SYSTEM_PROMPT, TOOL_SCHEMAS, TOOL_FUNCTIONS, logger)

for e in logger.get_events():
  print(e["timestamp"],e["stage"], "-",e["detail"])
print("\n FINAL ANSWER:\n", answer)


