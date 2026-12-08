from task_agent.tools import add_task,list_tasks,complete_task,write_note,read_note

print(add_task("Review PR","2026-12-09","high"))
print(list_tasks)
print(complete_task(1))
print(list_tasks("all"))
print(write_note("test","hello"))
print(read_note("test"))
print(complete_task(99))