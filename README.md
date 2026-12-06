# Queue manager
Manage your queue with just a couple of internet connected devices

A small web app for displaying a live queue number: one device acts as the
**controller** (the person updating the number), and any number of screens act
as the **display** (a big number that updates in real time over Socket.IO).

## Requirements

- Python 3.10+ (developed with 3.13)
- Internet access on every device: the pages load Tailwind, the Socket.IO
  client and the logo from CDNs, and the display plays `static/ding.mp3`

## Running locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

The server listens on `0.0.0.0:5000`.

`flask run` (with `FLASK_APP=app.py`) also works and delivers the same
real-time updates — both run modes were verified.

## Running with Docker

```bash
docker build -t queue-manager .
docker run -p 5000:5000 queue-manager
```

## Using it

Open the app on each device (replace `HOST` with the server's IP or hostname):

### Controller — `http://HOST:5000/controller`

For the person managing the queue (phone/tablet/laptop):

- **Imposta** — type any number ≥ 0 and press *Imposta* to set it.
- **Prossimo** — jumps to the next number (current + 1) and sets it in one click.
- The "Numero corrente" card stays in sync with every display automatically.

### Display — `http://HOST:5000/display`

For the screen everyone watches (TV, projector, tablet in kiosk mode):

- Shows the current number in a huge font, scaled to the screen.
- Updates instantly when the controller changes the number.
- Plays a short "ding" sound on every update.

> Note: browsers block audio until the page has been interacted with at least
> once. Tap/click the display page once after opening it so the sound is
> allowed to play.

### REST endpoint

The number can also be set programmatically:

```bash
curl -X POST http://HOST:5000/set/42
```

This updates the state on the server and broadcasts `number_update` to all
connected controller and display clients.

## Good to know

- **State is in memory only.** There is no database; restarting the server
  resets the number to `0`.
- There is no root (`/`) page — go directly to `/controller` or `/display`.
- No authentication: keep the server on a trusted network.
- The display and controller must be able to reach the server on port 5000.
