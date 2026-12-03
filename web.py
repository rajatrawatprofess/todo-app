#!/usr/bin/env python3
"""Web interface for the to-do app.

Run:  python3 web.py [port]     (default port 8000)
Then open http://localhost:8000 in your browser.

Uses the same todos.json as the command-line app, so tasks added in
either place show up in both. Standard library only.
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from todo import load, save

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>To-Do List</title>
<style>
  :root { --bg:#f5f6f8; --card:#fff; --text:#1d2330; --muted:#7a8394; --accent:#3b6ef5; --line:#e3e6eb; }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#14171c; --card:#1e232b; --text:#e6e9ef; --muted:#8a93a3; --accent:#6c93ff; --line:#2c323c; }
  }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--bg); color:var(--text);
         font:16px/1.5 system-ui, -apple-system, "Segoe UI", sans-serif; }
  main { max-width:560px; margin:48px auto; padding:0 16px; }
  h1 { font-size:1.6rem; margin:0 0 4px; }
  #count { color:var(--muted); margin:0 0 20px; font-size:.9rem; }
  form { display:flex; gap:8px; margin-bottom:16px; }
  input[type=text] { flex:1; padding:10px 12px; font:inherit; color:inherit; background:var(--card);
         border:1px solid var(--line); border-radius:8px; }
  input[type=text]:focus { outline:2px solid var(--accent); border-color:transparent; }
  button { font:inherit; cursor:pointer; border:0; border-radius:8px; }
  .add { padding:10px 18px; background:var(--accent); color:#fff; font-weight:600; }
  ul { list-style:none; margin:0; padding:0; background:var(--card); border:1px solid var(--line); border-radius:10px; }
  li { display:flex; align-items:center; gap:12px; padding:12px 14px; border-top:1px solid var(--line); }
  li:first-child { border-top:0; }
  li input { width:18px; height:18px; accent-color:var(--accent); cursor:pointer; }
  li span { flex:1; word-break:break-word; }
  li.done span { text-decoration:line-through; color:var(--muted); }
  .del { background:none; color:var(--muted); font-size:1.2rem; padding:0 6px; }
  .del:hover { color:#e5484d; }
  .empty { padding:24px; text-align:center; color:var(--muted); }
  .clear { margin-top:12px; background:none; color:var(--muted); font-size:.9rem; padding:4px 0; }
  .clear:hover { color:#e5484d; }
</style>
</head>
<body>
<main>
  <h1>To-Do List</h1>
  <p id="count"></p>
  <form id="add">
    <input type="text" id="task" placeholder="What needs doing?" autocomplete="off" required>
    <button class="add">Add</button>
  </form>
  <ul id="list"></ul>
  <button class="clear" id="clear" hidden>Clear all tasks</button>
</main>
<script>
const list = document.getElementById("list");

async function api(method, path, body) {
  const res = await fetch(path, {
    method, headers: {"Content-Type": "application/json"},
    body: body ? JSON.stringify(body) : undefined,
  });
  render(await res.json());
}

function render(todos) {
  list.innerHTML = "";
  if (!todos.length) list.innerHTML = '<li class="empty">No tasks yet. Add one above.</li>';
  todos.forEach((t, i) => {
    const li = document.createElement("li");
    if (t.done) li.className = "done";
    const box = Object.assign(document.createElement("input"), {type: "checkbox", checked: t.done});
    box.onchange = () => api("POST", `/api/todos/${i}/toggle`);
    const span = Object.assign(document.createElement("span"), {textContent: t.task});
    const del = Object.assign(document.createElement("button"), {className: "del", textContent: "\\u00d7", title: "Delete"});
    del.onclick = () => api("DELETE", `/api/todos/${i}`);
    li.append(box, span, del);
    list.append(li);
  });
  const left = todos.filter(t => !t.done).length;
  document.getElementById("count").textContent =
    todos.length ? `${left} of ${todos.length} remaining` : "";
  document.getElementById("clear").hidden = !todos.length;
}

document.getElementById("add").onsubmit = e => {
  e.preventDefault();
  const input = document.getElementById("task");
  const task = input.value.trim();
  if (task) api("POST", "/api/todos", {task});
  input.value = "";
  input.focus();
};
document.getElementById("clear").onclick = () => {
  if (confirm("Delete all tasks?")) api("DELETE", "/api/todos");
};
api("GET", "/api/todos");
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, ctype="application/json"):
        data = body.encode() if isinstance(body, str) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def parts(self):
        return [p for p in self.path.split("?")[0].split("/") if p]

    def index(self, todos, raw):
        try:
            i = int(raw)
            if 0 <= i < len(todos):
                return i
        except ValueError:
            pass
        return None

    def do_GET(self):
        p = self.parts()
        if p == []:
            self.send(200, PAGE, "text/html")
        elif p == ["api", "todos"]:
            self.send(200, load())
        else:
            self.send(404, {"error": "not found"})

    def do_POST(self):
        p, todos = self.parts(), load()
        if p == ["api", "todos"]:
            length = int(self.headers.get("Content-Length", 0))
            try:
                task = str(json.loads(self.rfile.read(length) or b"{}").get("task", "")).strip()
            except (json.JSONDecodeError, AttributeError):
                task = ""
            if not task:
                return self.send(400, {"error": "task is required"})
            todos.append({"task": task, "done": False})
        elif len(p) == 4 and p[:2] == ["api", "todos"] and p[3] == "toggle":
            i = self.index(todos, p[2])
            if i is None:
                return self.send(404, {"error": "no such task"})
            todos[i]["done"] = not todos[i]["done"]
        else:
            return self.send(404, {"error": "not found"})
        save(todos)
        self.send(200, todos)

    def do_DELETE(self):
        p, todos = self.parts(), load()
        if p == ["api", "todos"]:
            todos = []
        elif len(p) == 3 and p[:2] == ["api", "todos"]:
            i = self.index(todos, p[2])
            if i is None:
                return self.send(404, {"error": "no such task"})
            todos.pop(i)
        else:
            return self.send(404, {"error": "not found"})
        save(todos)
        self.send(200, todos)


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"To-do app running at http://localhost:{port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
