# Event RSVP Manager

A lightweight, browser-based RSVP tool for small and personal events. Guests
respond with a name, an attendance choice (Yes / No / Maybe), and an optional
message — no account, no app install. Hosts see responses live, each tagged by
status, with a running attendance summary.

Project: Software Engineering (DLMCSPSE01)
Author: Jayadev Rengar — Matriculation ID 42309475

---

## Project structure

```
.
├── backend/            Flask REST API
│   ├── app.py
│   ├── rsvps.json      seed/test data
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/           static multi-page site
│   ├── home.html  services.html  rsvp.html  about.html  contact.html
│   ├── styles.css  config.js
│   ├── nginx.conf
│   └── Dockerfile
└── docker-compose.yml
```

---

## Option A — Run with Docker (recommended)

Requires Docker and the Docker Compose plugin.

```bash
docker compose up --build
```

Then open:

- Front end: http://localhost:8080
- Backend API: http://localhost:5000

Stop with `Ctrl+C`, then `docker compose down`.

---

## Option B — Run locally without Docker

### 1. Start the backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

The API starts on http://127.0.0.1:5000.

### 2. Serve the front end

In a second terminal:

```bash
cd frontend
python -m http.server 8080
```

Open http://localhost:8080/home.html.

> If your backend runs somewhere other than `http://127.0.0.1:5000`,
> edit the `API_BASE` value in `frontend/config.js`.

---

## API reference

| Method | Path      | Purpose                                  |
|--------|-----------|------------------------------------------|
| POST   | `/rsvp`   | Submit one RSVP (name, attending, message) |
| GET    | `/guests` | Return all RSVPs                          |
| GET    | `/stats`  | Return counts by status (Yes/No/Maybe/total) |
| GET    | `/health` | Liveness check                            |

Example submission:

```bash
curl -X POST http://127.0.0.1:5000/rsvp \
  -H "Content-Type: application/json" \
  -d '{"name":"Priya Sharma","attending":"Yes","message":"See you there!"}'
```

---

## Deploying to the cloud

1. Deploy the `backend/` container to a host such as Render or Railway. Note the
   public URL it gives you (e.g. `https://rsvp-backend.onrender.com`).
2. Set `API_BASE` in `frontend/config.js` to that URL.
3. Deploy the `frontend/` container, or host the static files on any static host.

---

## Technical debt

Deliberately deferred, recorded here for transparency:

- Flat JSON storage instead of a database (fine for small events; would not scale).
- No authentication or per-event separation (single shared guest list).
- Contact form is a front-end demo with no backend persistence.
- No automated test suite; testing was manual and via direct API calls.

## Third-party libraries

Flask, Flask-CORS, gunicorn (backend); nginx (frontend container). No third-party
application code was copied or modified.
