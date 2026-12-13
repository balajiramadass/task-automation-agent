from shared.llm import call_claude_with_tools
from shared.logger import StepLogger

MAX_ITERATIONS =6

class AgentRun:
  """A pausable agen run Call Advance() until it return 'done'."""
  def __init__(self, question, system, tools, tool_fucntions, logger:StepLogger, risky_tools=None, max_iterations= MAX_ITERATIONS):
    self.system=system
    self.tools = tools
    self.tool_functions = tool_fucntions
    self.logger = logger
    self.risky_tools= risky_tools or set()
    self.max_iterations = max_iterations
    self.messages=[{"role": "user","content":question}]
    self.iteration =0
    self.done=False
    self.answer= None
    self.pending= None
    self._blocks=[]
    self._results=[]

  def advance(self,decision=None) -> str:
    if self.pending is not None:
      if decision is None:
        return "waiting"
      block, self.pending= self.pending, None
      self.logger.log("approval",f"{'Approved' if decision else 'Denied'}: {block['name']}")
      self._execute(block, allowed=decision)
    
    while not self.done:
      
      if self._blocks:
        block= self._blocks.pop(0)
        self.logger.log("tool_call", f"{block['name']}({block['input']})" )
        if block["name"] in self.risky_tools:
          self.pending = block
          self.logger.log("approval", f"Approval needed for {block['name']}({block['input']})")
          return "waiting"
        self._execute(block, allowed=True)
        continue

      if self._results:
        self.messages.append({"role":"user","content":self._results})
        self._results=[]

      if self.iteration >= self.max_iterations:
        self.logger.log("Error","Hit MAX_ITERATIONS without a final answer")
        self.answer="I couldn't finish with the step limit"
        self.done= True
        break

      self.iteration +=1
      self.logger.log("agent",f"Iteration {self.iteration} of {self.max_iterations}")
      data=call_claude_with_tools(self.system, self.messages, self.tools, self.logger)
      content = data["content"]
      self.messages.append({"role":"assistant","content":content})

      if data["stop_reason"] != "tool_use":
        self.answer ="".join(b["text"] for b in content if b["type"] =="text")
        self.logger.log("answer", self.answer)
        self.done = True
        break

      self._blocks=[b for b in content if b["type"]=="tool_use"]

    return "done" if self.done else "waiting"

  def _execute(self, block, allowed: bool):
        name, args = block["name"], block["input"]
        if not allowed:
            result = "The user DENIED this action. It was not done. Do not retry it."
        else:
            try:
                result = self.tool_functions[name](**args)
            except Exception as e:
                result = f"Tool error: {e}"
                self.logger.log("error", result)
        self.logger.log("tool_result", f"{name} returned {len(result)} characters: {result[:150]!r}")
        self._results.append({"type": "tool_result", "tool_use_id": block["id"], "content": result})


def run_agent(question, system, tools, tool_functions, logger,
       max_iterations=MAX_ITERATIONS, risky_tools=None, approve=None) -> str:
    """Terminal version: asks `approve(name, args)` whenever the run pauses."""
    run = AgentRun(question, system, tools, tool_functions, logger, risky_tools, max_iterations)
    status = run.advance()
    while status == "waiting":
        allowed = approve(run.pending["name"], run.pending["input"]) if approve else False
        status = run.advance(allowed)
    return run.answer

