# Study Coach Microservice (Cloud-Ready Intelligent Prototype)

A cloud-ready microservice that creates a **personalized study plan** from user constraints:
- available hours per day
- days until exam
- subjects and weights
- energy curve preference (morning/afternoon/night)
- break policy (Pomodoro or custom)

**Intelligent** part: a heuristic optimizer that allocates study blocks using weighted priorities + fatigue rules.
(Designed to be AI-ready: swap planner adapter for an ML/LLM strategy later.)

Plans are **saved in memory** per API key; you can list your plans and fetch one by id.

This repo demonstrates:
1) Clean Architecture  
2) REST API Design  
3) Docker containerization  
4) CI concept (GitHub Actions)  
5) Observability (JSON logs + Prometheus metrics)  
6) Security basics (API key auth, validation, rate limiting)  
7) AI-ready strategy port (planner interface)

---

## Run (Docker)
```bash
docker compose up --build
```

- API: http://localhost:8090
- Swagger: http://localhost:8090/docs
- Metrics: http://localhost:8090/metrics

---

## Auth
All `/v1/*` endpoints require:
- `X-API-Key: dev-key` (override with `API_KEY` env var)

---

## API

### POST /v1/plan
Creates a day-by-day study plan and saves it. Returns the full plan with `id` and `created_at`.

Request:
```json
{
  "days_until_exam": 10,
  "hours_per_day": 3,
  "energy_peak": "evening",
  "break_policy": {"mode":"pomodoro","focus_minutes":25,"break_minutes":5},
  "subjects": [
    {"name":"Math","weight":0.5},
    {"name":"Physics","weight":0.3},
    {"name":"English","weight":0.2}
  ]
}
```

Response (example):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "created_at": "2026-03-06T12:00:00Z",
  "total_days": 10,
  "daily_hours": 3,
  "blocks": [
    {"day": 1, "label": "Math", "start": "16:00", "duration_minutes": 25},
    {"day": 1, "label": "Break", "start": "16:25", "duration_minutes": 5},
    ...
  ],
  "notes": ["Schedule is generated deterministically..."]
}
```

### GET /v1/plans
Lists all plans created with your API key (newest first). Each item: `id`, `created_at`, `total_days`, `daily_hours`, `subject_names`.

### GET /v1/plans/{plan_id}
Returns one plan by id. Returns 404 if not found or not owned by your API key.

### GET /health/live
### GET /health/ready
### GET /metrics

---

## Clean Architecture
```
app/
  core/          # domain entities + pure rules
  usecases/      # application orchestration
  ports/         # interfaces
  adapters/      # web + planner implementations
  infra/         # settings + logging
```

---

## CI
`.github/workflows/ci.yml` runs:
- ruff lint
- pytest
- docker build
# special_topics
