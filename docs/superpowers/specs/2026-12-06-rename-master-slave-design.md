# Design: Replace "master"/"slave" terminology

Date: 2026-12-06
Status: Approved by partner (chose controller/display)

## Intent

The app uses "master"/"slave" to name its two roles (the page that sets the
queue number, and the page that displays it). These terms carry slavery
connotations; replace them with neutral, descriptive terminology.

## Goals

- No occurrence of "master"/"slave" remains in code, templates, or docs.
- App behavior is unchanged: same Socket.IO events, same `/set/<int:value>` API,
  same in-memory state.

## Non-goals

- No redirects from the old `/master` and `/slave` URLs (partner was offered
  this and did not ask for it). Old URLs will 404 after the change.
- No other refactoring, no new features, no tests added (project has none).

## Approaches considered

1. **controller / display** — chosen. Describes what each page does; neutral;
   reads naturally in URLs (`/controller`, `/display`).
2. admin / viewer — rejected: "admin" implies permissions/auth the app lacks.
3. host / client — rejected: vague about roles; the control page is also a client.

## The change

- `app.py`: routes `/master` → `/controller`, `/slave` → `/display`; handler
  functions `master()`/`slave()` → `controller()`/`display()`; rendered template
  filenames updated.
- `templates/master.html` → `templates/controller.html`; `templates/slave.html`
  → `templates/display.html` (git mv / plain rename); `<title>` tags updated
  ("Queue Manager — Master" → "Queue Manager — Controller", "Slave Display" →
  "Display").
- `templates/index.html` (orphaned/unused): "Master Controls" heading and
  "Master sends update via HTTP" comment reworded to "Controller".
- `AGENTS.md`: all mentions of master/slave updated to controller/display,
  including the verification section (`/slave` → `/display`).
- `README.md`, `Dockerfile`, `static/`: no occurrences found (verified by grep);
  no changes needed.

## Verification

Manual, per AGENTS.md:

1. Start the server (`python app.py`).
2. `curl -X POST localhost:5000/set/42` → succeeds.
3. `curl localhost:5000/display` → renders 42.
4. `curl localhost:5000/controller` → renders the control UI.
5. Grep the tree for `master|slave` (case-insensitive) → zero matches in
   source/templates/docs (excluding .venv, __pycache__, .git).
6. Optional: python-socketio client confirms `number_update` broadcast.