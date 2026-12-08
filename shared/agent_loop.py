from shared.llm import call_claude_with_tools
from shared.logger import StepLogger

MAX_ITERATIONS =6

def run_agent(question:str,system :str, tools:list, tool_function:dict, logger:StepLogger, max_iterations: int = MAX_ITERATIONS) -> str:

  messages =[{"role":"user", "content": question}]

  for i in range(max_iterations):
    logger.log("agent",f"Iteration {i+1} of {max_iterations}")
    data= call_claude_with_tools(system, messages, tools, logger)
    content =data["content"]
    messages.append({"role":"assistant", "content": content})

    #no tool requested -> final answer
    if data['stop_reason'] != "tool_use":
      final="".join(b["text"] for b in content if b["type"]=="text")
      logger.log("answer", final)
      return final

    tool_results=[]
    for block in content:
      if block["type"] != "tool_use":
        continue
      name, args = block["name"], block["input"]
      logger.log("tool_call",f"{name}({args})")
      try:
        result= tool_function[name](**args)
      except Exception as e:
        result= f"Tool error: {e}"
        logger.log("error", result)
      logger.log("tool_result", f"{name} returned {len(result)} characters:{result[:150]!r}")

      tool_results.append({"type": "tool_result", "tool_use_id":block["id"],"content": result })
    messages.append({"role":"user", "content":tool_results})  

  logger.log("error","HIT max iterations without final answer")
  return "I couldn't finish within the step limit."
  

