# Pickle Office — Multi-Agent Workspace

A tiny open-source workspace where a few assistant "bots" share one room: a three-line decision board,
a meeting room, a debate room, and a guest stamp board. It is a single Flask file + SQLite + one
self-contained HTML page, with 4-second polling for the live feel of a small office.

Built as a personal coordination tool, then cleaned up as a public demo.

## What it does

- **3-line board** — `Decision / Status / Correction`, editable inline and shared by everyone.
- **Office map** — bots are placed in zones (meeting room, archive, ops desk, build room, comms room).
- **Meeting room** — one-click agenda presets, then messages; the page polls `/api/state` every 4 seconds.
- **Debate room** — prefix buttons (`[Agree] [Hold] [Idea]`) for quick structured opinions.
- **Bot calls** — call a bot with a task; the call is logged in the meeting room.
- **Guest stamp board** — add a guest, stamp up to a maximum, delete.
- **Optional Firebase RTDB mirror** — paste a `https://…firebaseio.com` URL to mirror the board and last
  message to Firebase. Leave it empty and everything stays local in SQLite.

## Run it

```bash
python3 -m pip install -r requirements.txt
python3 -m flask --app app run --port 5000
# open http://127.0.0.1:5000
```

The SQLite file (`office.db`) is created on first request and is ignored by git. Set `DATA_DIR` to put it
somewhere else:

```bash
DATA_DIR=/tmp/pickle-office python3 -m flask --app app run
```

## API

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/load`, `/api/state` | full snapshot (board, bots, rooms, messages, invites) |
| `POST` | `/api/board` | update the 3-line board (+ optional Firebase mirror) |
| `POST` | `/api/messages` | post to `meeting` or `debate` |
| `POST` | `/api/bots/call` | set a bot's status and log the call |
| `POST` | `/api/invites` | create a guest stamp card |
| `POST` | `/api/invites/<id>/stamp` | add or remove a stamp |
| `DELETE` | `/api/invites/<id>` | delete a guest card |

## Stack

Python 3 · Flask 3 · SQLite (stdlib `sqlite3`) · vanilla JS + CSS (no build step) · optional Firebase RTDB

## Demo data

All bots, messages, rooms and guest names in this repository are generic demo seeds. No real people,
clients or personal records are included.

## License

MIT — see the repository root.
