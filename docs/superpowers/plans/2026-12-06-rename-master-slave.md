# Rename master/slave → controller/display Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace every "master"/"slave" occurrence in the queue-manager app with "controller"/"display", with zero behavior change.

**Architecture:** Pure rename: two Flask routes and their handlers, two template files (plus their `<title>` tags), one heading/comment in the orphaned `index.html`, and the `AGENTS.md` doc. The `/set/<int:value>` API and the `number_update` Socket.IO event are untouched.

**Tech Stack:** Flask + Flask-SocketIO (Python), no build step.

**Spec:** `docs/superpowers/specs/2026-12-06-rename-master-slave-design.md`

## Global Constraints

- No behavior change: `/set/<int:value>` and the `number_update` event stay exactly as they are.
- No redirects from the old `/master` and `/slave` URLs (they will 404 — intended per spec).
- No new tests, dependencies, or tooling (the project has none).
- After all tasks: case-insensitive grep for `master|slave` over `app.py`, `templates/`, `AGENTS.md`, `README.md`, `Dockerfile` returns zero matches. (`docs/superpowers/` is excluded — the spec/plan intentionally quote the old terms while describing the change.)

## Review Focus

- Stale terminology in user-visible places (page `<title>`, heading, code comment) — pinned by the grep steps in Task 1 Step 5 and Task 2 Step 2.
- A route rendering a template filename that no longer exists → 500 — pinned by the server smoke test in Task 1 Step 6.
- Old URLs returning 404 — expected per spec, not a defect; no test needed.

---

### Task 1: Rename templates, routes, and page copy

**Files:**
- Rename: `templates/master.html` → `templates/controller.html`
- Rename: `templates/slave.html` → `templates/display.html`
- Modify: `app.py:9-15` (routes, handler functions, `render_template` calls)
- Modify: `templates/controller.html:6` (`<title>`)
- Modify: `templates/display.html:6` (`<title>`)
- Modify: `templates/index.html:11` (heading), `templates/index.html:25` (comment)

**Interfaces:**
- Consumes: nothing.
- Produces: routes `/controller` and `/display` served by handlers `controller()` and `display()` in `app.py`; templates `templates/controller.html` and `templates/display.html`.

- [ ] **Step 1: Rename the template files**

The git repo has no commits (files are untracked), so `git mv` fails — use plain `mv`:

```bash
mv templates/master.html templates/controller.html
mv templates/slave.html templates/display.html
```

Check: `ls templates/` shows exactly `index.html controller.html display.html`.

- [ ] **Step 2: Update `app.py` routes and handlers**

Replace the two route blocks (lines 9–15) with:

```python
@app.route("/controller")
def controller():
    return render_template("controller.html", number=current_number)

@app.route("/display")
def display():
    return render_template("display.html", number=current_number)
```

Leave `set_number`, the `socketio.emit` call, and everything else untouched.

- [ ] **Step 3: Update the page titles**

- `templates/controller.html:6`: `<title>Queue Manager — Master</title>` → `<title>Queue Manager — Controller</title>`
- `templates/display.html:6`: `<title>Slave Display</title>` → `<title>Display</title>`

- [ ] **Step 4: Update the orphaned `index.html`**

- Line 11: `<h3>Master Controls</h3>` → `<h3>Controller Controls</h3>`
- Line 25: `// Master sends update via HTTP` → `// Controller sends update via HTTP`

- [ ] **Step 5: Grep the app files**

Run: `grep -rin 'master\|slave' app.py templates/`
Expected: no output (exit code 1).

- [ ] **Step 6: Server smoke test**

Start the server in the background: `.venv/bin/python app.py`, then:

```bash
curl -s -X POST localhost:5000/set/42        # expect: Number updated to 42
curl -s localhost:5000/display | grep 'id="number"'   # expect: <span id="number" ...>42</span>
curl -s -o /dev/null -w '%{http_code}\n' localhost:5000/controller   # expect: 200
curl -s -o /dev/null -w '%{http_code}\n' localhost:5000/slave        # expect: 404 (old URL gone, intended)
```

Then stop the server. Optional (spec item 6): a `python-socketio` client confirming `number_update` is broadcast — the Socket.IO code is untouched by this rename, so this is belt-and-braces.

- [ ] **Step 7: (no commit — Task 2 commits once, after docs are updated)**

---

### Task 2: Update docs, verify tree-wide, commit

**Files:**
- Modify: `AGENTS.md` (mentions on lines 3, 12, 14, 18)

**Interfaces:**
- Consumes: renamed routes `/controller`, `/display` and templates from Task 1.
- Produces: nothing further.

- [ ] **Step 1: Update `AGENTS.md`**

Apply these exact replacements:

- Line 3: `a "master" page sets the number, "slave" display clients update live` → `a "controller" page sets the number, "display" clients update live`
- Line 12: `` `/master` (control UI), `/slave` (big-number display) `` → `` `/controller` (control UI), `/display` (big-number display) ``
- Line 14: `` `slave.html` loads the socket.io JS client `` → `` `display.html` loads the socket.io JS client ``
- Line 18: `` check `/slave` renders 42 `` → `` check `/display` renders 42 ``

- [ ] **Step 2: Tree-wide grep verification**

Run: `grep -rin --exclude-dir=.venv --exclude-dir=__pycache__ --exclude-dir=.git --exclude-dir=docs .`
Expected: no output. This covers `app.py`, `templates/`, `AGENTS.md`, `README.md`, `Dockerfile`, `requirements.txt`.

- [ ] **Step 3: Commit**

The repo exists but has no commits; `.venv/` and `__pycache__/` must stay untracked (no `.gitignore` exists — do not add one, out of scope):

```bash
git add app.py templates/ AGENTS.md README.md Dockerfile requirements.txt docs/
git commit -m "refactor: replace master/slave terminology with controller/display"
```