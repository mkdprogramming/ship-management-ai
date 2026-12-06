# 🚢 Ship Management AI

![Python](https://img.shields.io/badge/Python-3.12-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688) ![Docker](https://img.shields.io/badge/Docker-ready-2496ED) ![GitHub Actions](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF) ![License: MIT](https://img.shields.io/badge/License-MIT-green)

Manage vessels, voyages and maintenance — with a local-heuristic **AI route & fuel optimiser** that picks the most fuel-efficient speed for a distance, weather and deadline. No API key needed.

## What it does
- CRUD for vessels (seeded: MV Padma Star, MV Meghna Queen, MV Jamuna Express) and voyages (Chattogram → Singapore etc.).
- `POST /optimise-route` returns the cheapest speed, ETA and fuel estimate.
- `GET /maintenance` lists alerts due within 14 days, soonest first.

## Features
- [x] SQLite persistence (stdlib `sqlite3`, auto-seeded)
- [x] Route-fuel optimiser (weather × speed heuristic)
- [x] Maintenance alerts
- [x] Docker + CI

## Architecture
```
Client ──▶ FastAPI (src/main.py) ──▶ optimizer.py (fuel heuristic)
                                  └─▶ SQLite (src/db.py, data/ship.db)
```
Fuel ≈ `distance × weather_factor × speed_factor / 100` — calm 1.0, moderate 1.15, rough 1.35; faster speeds cost disproportionately more fuel.

## Tech Stack
| Layer | Choice |
|---|---|
| API | FastAPI + Pydantic |
| Data | SQLite |
| AI | Local heuristic optimiser |
| Tests | pytest + FastAPI TestClient |
| DevOps | Docker, docker-compose, GitHub Actions |

## Quickstart
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn src.main:app --reload   # http://localhost:8000/docs
pytest -q
```

## Docker
```bash
docker build -t ship-management-ai .
docker run -p 8000:8000 ship-management-ai
# or: docker compose up --build
```

## API Endpoints
| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET/POST | `/vessels` | List / add vessels |
| GET/POST | `/voyages` | List / add voyages (with fuel estimate) |
| POST | `/optimise-route` | Cheapest speed + ETA + fuel |
| GET | `/maintenance` | Alerts due ≤ 14 days |

## Project Structure
```
ship-management-ai/
├── src/main.py src/db.py src/optimizer.py
├── data/  (SQLite DB created on first run)
├── tests/test_main.py
├── Dockerfile docker-compose.yml .github/workflows/ci.yml
├── requirements.txt .env.example
└── README.md LICENSE
```

## Roadmap
- [ ] Crew roster + cargo manifests
- [ ] Live weather API input
- [ ] Map view of voyages

## License
MIT — see `LICENSE`.

---

Built by Md Muktadir Rahman — AI Software Engineer | DevOps

## Demo UI

A static demo page is included at `static/index.html`, served by the app at **GET `/ui`**
(e.g. `http://localhost:8000/ui`). It calls only the endpoints already defined in `src/main.py`
and needs no build step or CDN. Full API docs remain at `/docs`.
