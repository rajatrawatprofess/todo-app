#!/usr/bin/env python3
"""A simple command-line to-do list application.

Usage:
    python todo.py add "Buy milk"
    python todo.py list
    python todo.py done 1
    python todo.py remove 1
    python todo.py clear
"""
import json
import sys
from pathlib import Path

DATA_FILE = Path(__file__).with_name("todos.json")


def load():
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text())
    return []


def save(todos):
    DATA_FILE.write_text(json.dumps(todos, indent=2))


def get_index(todos, arg):
    try:
        i = int(arg) - 1
        if 0 <= i < len(todos):
            return i
    except ValueError:
        pass
    sys.exit(f"Error: no task #{arg}")


def main(argv):
    if not argv:
        sys.exit(__doc__)
    cmd, args = argv[0], argv[1:]
    todos = load()

    if cmd == "add" and args:
        todos.append({"task": " ".join(args), "done": False})
        save(todos)
        print(f"Added task #{len(todos)}")
    elif cmd == "list":
        if not todos:
            print("No tasks yet.")
        for n, t in enumerate(todos, 1):
            print(f"{n}. [{'x' if t['done'] else ' '}] {t['task']}")
    elif cmd == "done" and args:
        i = get_index(todos, args[0])
        todos[i]["done"] = True
        save(todos)
        print(f"Completed: {todos[i]['task']}")
    elif cmd == "remove" and args:
        t = todos.pop(get_index(todos, args[0]))
        save(todos)
        print(f"Removed: {t['task']}")
    elif cmd == "clear":
        save([])
        print("All tasks cleared.")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
