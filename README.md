# To-Do App

A simple to-do list written in Python (standard library only), with both a
command-line interface and a web interface. Both share the same `todos.json`,
so tasks added in one show up in the other.

## Web interface

```bash
python3 web.py          # then open http://localhost:8000
python3 web.py 9000     # use a different port
```

Add tasks, tick them off, delete them, or clear the list from the browser.

## Command line

```bash
python3 todo.py add "Buy milk"   # add a task
python3 todo.py list             # show tasks
python3 todo.py done 1           # mark task 1 complete
python3 todo.py remove 1         # delete task 1
python3 todo.py clear            # delete all tasks
```

## JSON API (used by the web page)

| Method | Path                     | Action                     |
|--------|--------------------------|----------------------------|
| GET    | `/api/todos`             | List tasks                 |
| POST   | `/api/todos`             | Add `{"task": "..."}`      |
| POST   | `/api/todos/<i>/toggle`  | Toggle done (0-based `i`)  |
| DELETE | `/api/todos/<i>`         | Delete task                |
| DELETE | `/api/todos`             | Delete all tasks           |
