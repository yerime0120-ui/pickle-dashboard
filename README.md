# AI Builder Portfolio — @yerime0120-ui

Four small web tools that I briefed, prototyped, tested and shipped with an AI pair builder.
No build step, no framework, no team: every project here runs from plain files.

**Live portfolio:** https://yerime0120-ui.github.io/pickle-dashboard/

| Project | What it is | Type | Link |
| --- | --- | --- | --- |
| **Apartment Auction Bid Calculator** | Paste a Korean court-auction listing → recommended bid, expected net profit, acquisition tax, ROI, and a printable A4 bid sheet | Live web app (single HTML) | [`./auction-calculator/`](./auction-calculator/) |
| **Shorts Maker** | Five-tab workbench for short-form video: hooks, script, editor brief, marketplace copy with a banned-word check, replies, quotes | Live web app (single HTML) | [`./shorts-maker/`](./shorts-maker/) |
| **Service Landing Page Template** | Bilingual (KO/EN) one-file landing page with hero, pipeline, pricing, FAQ and a demo-request form | Live demo (static HTML) | [`./landing-page/`](./landing-page/) |
| **Pickle Office** | Flask + SQLite multi-agent workspace: three-line decision board, meeting/debate rooms, guest stamp board, 4-second polling | Open source (Python) | [`./pickle-office/`](./pickle-office/) |

## How I build

1. **Start from a real job** — a bid I had to place, a video I had to deliver, a page I had to ship.
2. **Prototype in conversation** — describe the screen, data and rule to an AI assistant; iterate on the working prototype until the numbers and wording are right.
3. **Test, then publish** — click through every state, check edge cases with real inputs, then ship on GitHub Pages (or run the Flask app locally).

## Structure

```
.
├── index.html              portfolio hub (this site's front page)
├── auction-calculator/     apartment auction bid calculator        — single HTML file
├── shorts-maker/           short-form script & delivery workbench   — single HTML file
├── landing-page/           bilingual service landing page           — single HTML file
├── pickle-office/          multi-agent workspace                    — Flask + SQLite + one HTML page
└── assets/shots/           screenshots used by the hub
```

## Run locally

```bash
# static apps: serve the repository root and open http://127.0.0.1:8000/
python3 -m http.server 8000

# the Flask workspace
cd pickle-office
python3 -m pip install -r requirements.txt
python3 -m flask --app app run --port 5000
```

Each static tool also works by opening its `index.html` directly from disk — no connection needed.

## Stack

- **Front-end:** vanilla HTML / CSS / JavaScript, one file per tool, zero dependencies
- **Back-end:** Python 3 · Flask · SQLite (stdlib) · optional Firebase Realtime Database mirror
- **Hosting:** GitHub Pages for the static apps
- **Also used:** print / PDF styling, text parsing, `localStorage`, `fetch` polling, KO ⇄ EN language toggle

## Demo data

All names, addresses, phone numbers, business details and sample listings in these demos are
placeholders or synthetic examples. No real person, client or record is included.

## License

MIT — see [LICENSE](./LICENSE).
