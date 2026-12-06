# AGENTS.md

Single-file Flask + Flask-SocketIO app for a shared queue-number display: a "controller" page sets the number, "display" clients update live over Socket.IO.

## Running

- `python app.py` serves on `0.0.0.0:5000` (eventlet async mode).
- `flask run` also works. Verified 2026-12-06: both run modes deliver Socket.IO broadcasts over WebSocket, despite the "IMPORTANT: run with socketio.run, not flask run" comment in `app.py`. The `Dockerfile` CMD uses `flask run`.

## Architecture notes

- The whole backend is `app.py` (~27 lines). Routes: `/controller` (control UI), `/display` (big-number display), `POST /set/<int:value>` (sets state, broadcasts `number_update`). There is no `/` route — `templates/index.html` is orphaned/unused.
- State is a module global (`current_number`), in-memory only; it resets on restart. No DB, no auth, no persistence.
- Frontend has no build step. `display.html` loads the socket.io JS client (4.7.2, CDN) and its logo from external URLs — display devices need internet access. `static/` contains only `ding.mp3`.

## Verification

- No tests, linter, CI, or git repo. Verify manually: start the server, `curl -X POST localhost:5000/set/42`, then check `/display` renders 42; use a `python-socketio` client to confirm the `number_update` event is actually broadcast.