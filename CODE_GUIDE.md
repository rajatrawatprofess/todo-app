# Code Guide

This guide explains how the to-do app is put together and how to change it.
You don't need to be an expert: most changes touch one or two places.

## The files

| File        | What it does                                              |
|-------------|-----------------------------------------------------------|
| `todo.py`   | Storage (`load`/`save`) and the command-line interface    |
| `web.py`    | The web server, the JSON API and the web page (HTML/CSS/JS) |
| `todos.json`| Your task data. Created automatically; not stored in git  |
| `README.md` | Short user instructions                                   |

Both interfaces share `load()` and `save()` from `todo.py`, so the data is always
the same. A task is stored like this:

```json
{"task": "Buy milk", "done": false}
```

## How a web request flows

1. The browser runs the JavaScript in the `PAGE` string in `web.py`.
2. That JavaScript calls the API, for example `POST /api/todos`.
3. `Handler.do_POST` in `web.py` reads the request, changes the list and calls `save()`.
4. The server sends the updated list back, and the page redraws it with `render()`.

## Where to make common changes

| I want to...                         | Change this                                         |
|--------------------------------------|-----------------------------------------------------|
| Change colours, fonts or spacing     | The `<style>` block inside `PAGE` in `web.py`       |
| Change the page text or layout       | The HTML inside `PAGE` (the `<main>` section)       |
| Change what a task looks like        | `render()` in the `<script>` inside `PAGE`          |
| Add a new field (e.g. `"priority"`)  | `do_POST` in `web.py` (store it) and `render()` (show it) |
| Add a new API route                  | `do_GET`, `do_POST` or `do_DELETE` in `web.py`      |
| Change the command-line commands     | `main()` in `todo.py`                               |
| Change where data is saved           | `DATA_FILE` at the top of `todo.py`                 |

## Example: add a "Clear completed" button

1. In `web.py`, add a button inside `<main>`, next to the existing clear button:
   ```html
   <button class="clear" id="clear-done">Clear completed</button>
   ```
2. In `web.py`, add this to `Handler.do_DELETE`, right after the `if p == ["api", "todos"]:` branch and **before** the `elif len(p) == 3` branch (otherwise that branch catches the request first):
   ```python
   elif p == ["api", "todos", "done"]:
       todos = [t for t in todos if not t["done"]]
   ```
3. In the `<script>` section of `PAGE`, add this with the other event handlers:
   ```js
   document.getElementById("clear-done").onclick = () => api("DELETE", "/api/todos/done");
   ```

Restart the server after editing `web.py` (Ctrl+C, then `python web.py`) so the change takes effect.

## Example: add a new API route

In `Handler.do_DELETE` in `web.py`, the route check looks like this:

```python
elif len(p) == 3 and p[:2] == ["api", "todos"]:
    i = self.index(todos, p[2])
```

To add a route, add another `if`/`elif` branch in the matching method (`do_GET`,
`do_POST` or `do_DELETE`), change `todos` as needed, and finish with:

```python
save(todos)
self.send(200, todos)
```

## Testing your change

Run the app and check it in the browser:

```bash
python web.py
```

Press Ctrl+C to stop it. Check the command-line version too:

```bash
python todo.py list
```

Adding a `print()` line is a quick way to see what a value looks like while the app runs.
The output shows in the terminal window.

## Saving and sharing your changes

After you edit a file, run these commands in the `todo-app` folder:

```bash
git add .
```
```bash
git commit -m "Describe what you changed"
```
```bash
git push
```

Git needs your name and email the first time you commit:

```bash
git config --global user.name "Your Name"
```
```bash
git config --global user.email "you@example.com"
```

Pushing needs GitHub access on your computer. If `git push` asks you to sign in,
follow the prompts, or use a personal access token from
https://github.com/settings/tokens as the password.

## Good habits

- Make one small change at a time, and test it before the next one.
- Keep a copy of `todos.json` if you have tasks you care about. It's in `.gitignore`, so git won't save it.
- If something breaks, undo your last edit with `git diff` to see what changed, then fix it or use `git checkout -- FILE` to restore the file from GitHub.
