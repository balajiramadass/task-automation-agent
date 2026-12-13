import json
from datetime import date
from pathlib import Path

DATA_DIR =Path(__file__).resolve().parent/ "data"
NOTES_DIR=DATA_DIR / "notes"
TASKS_FILE =DATA_DIR /"tasks.json"
NOTES_DIR.mkdir(parents=True, exist_ok=True)

def _load_tasks() -> list:
  if not TASKS_FILE.exists():
    return []
  return json.loads(TASKS_FILE.read_text(encoding="utf-8"))

def _save_tasks(tasks:list)->None:
  TASKS_FILE.write_text(json.dumps(tasks,indent=2),encoding="utf-8")

def get_today() ->str:
  return date.today().isoformat()

def add_task(title:str, due_date:str="", priority:str="medium") ->str:
  if priority not in ("low","medium","high"):
    return "Error: priotiry must be low, medium or high"
  tasks= _load_tasks()
  new_id= max([t["id"] for t in tasks],default=0) +1
  tasks.append({"id":new_id,"title":title, "due_date":due_date,"priority": priority,"status":"open"})
  _save_tasks(tasks)
  return f"Added task {new_id}:{title}(due {due_date or 'no date'}, {priority} priority)"


def list_tasks(status: str = "open") -> str:
    tasks = [t for t in _load_tasks() if status == "all" or t["status"] == status]
    if not tasks:
        return f"No {status} tasks."
    return "\n".join(
        f"[{t['id']}] {t['title']} | due {t['due_date'] or '-'} | {t['priority']} | {t['status']}"
        for t in tasks
    )

def complete_task(task_id:int) -> str:
  tasks =_load_tasks()
  for t in tasks:
    if t["id"] == task_id:
      t["status"]= "done"
      _save_tasks(tasks)
      return f"Marked task {task_id} as done: {t['title']}"
  return f"Error: no task with id {task_id}"

def _safe_note_path(filename:str) ->Path:
  name=Path(filename).name
  if not name.endswith((".txt",".md")):
    name +=".md"
  return NOTES_DIR / name

def write_note(filename:str, content:str) -> str:
  path=_safe_note_path(filename)
  path.write_text(content, encoding="utf-8")
  return f"Saved Note '{path.name}'({len(content)} characters)"

def read_note(filename:str) -> str:
  path=_safe_note_path(filename)
  if not path.exists():
    return f"error: note '{path.name}' deos not exist"
  return path.read_text(encoding="utf-8")

def delete_task(task_id:int)->str:
  tasks=_load_tasks()
  remaining=[t for t in tasks if t["id"]!= task_id]
  if len(remaining) == len(tasks):
    return f"Error: no task with id {task_id}"
  _save_tasks(remaining)
  return f"Deleted task {task_id}"


TOOL_FUNCTIONS = {
    "get_today": get_today,
    "add_task": add_task,
    "list_tasks": list_tasks,
    "complete_task": complete_task,
    "write_note": write_note,
    "read_note": read_note,
    "delete_task": delete_task
}

TOOL_SCHEMAS=[
  {"name": "get_today",
     "description": "Get today's date (YYYY-MM-DD). Call this before resolving words like 'tomorrow' or 'next Friday'.",
     "input_schema": {"type": "object", "properties": {}}},
  {"name": "add_task",
     "description": "Create a new task.",
     "input_schema": {"type": "object", "properties": {
         "title": {"type": "string", "description": "Short task title"},
         "due_date": {"type": "string", "description": "Due date as YYYY-MM-DD, or empty"},
         "priority": {"type": "string", "enum": ["low", "medium", "high"]}},
         "required": ["title"]}},
  {"name": "list_tasks",
     "description": "List tasks filtered by status.",
     "input_schema": {"type": "object", "properties": {
         "status": {"type": "string", "enum": ["open", "done", "all"]}}}},
    {"name": "complete_task",
     "description": "Mark a task as done using its numeric id (get ids from list_tasks).",
     "input_schema": {"type": "object", "properties": {
         "task_id": {"type": "integer"}}, "required": ["task_id"]}},
    {"name": "write_note",
     "description": "Save a text note as a file. Overwrites a note with the same name.",
     "input_schema": {"type": "object", "properties": {
         "filename": {"type": "string"}, "content": {"type": "string"}},
         "required": ["filename", "content"]}},
    {"name": "read_note",
     "description": "Read a saved note by filename.",
     "input_schema": {"type": "object", "properties": {
         "filename": {"type": "string"}}, "required": ["filename"]}},
    {"name": "delete_task",
      "description": "Permanently delete a task by numeric id. Requires user approval.",
     "input_schema": {"type": "object", "properties": {
         "task_id": {"type": "integer"}}, "required": ["task_id"]}
    }
]


RISKY_TOOLS={"delete_task"}



