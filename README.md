# Software Engineering Practices for AI Systems

- **Author:** Abdullrhman Aldajani
- **Organization:** SDAIA Academy
- **Scope:** Day 1 - Turn a pre-fitted ticket priority model into a small, testable FastAPI service

Suggests an initial ticket priority (`normal` or `high`, plus `score` and `model_version`) from synthetic support ticket inputs without changing, assigning, or closing tickets.

## Observed API Result

Request (`POST /v1/predict`):

```json
{
  "hours_open": 2,
  "followups": 0,
  "service_interrupted": false
}
```

Response (`200 OK`):

```json
{
  "priority": "normal",
  "score": 0.004084,
  "model_version": "synthetic-lr-v1"
}
```

## Endpoints

- `POST /v1/predict` - returns `priority`, `score`, and `model_version` (`200`, `422`, or `503`).
- `GET /health` - liveness check (`200 OK` even when the model fails to load).
- `GET /ready` - readiness check (`200 OK` when loaded, `503` when unavailable).
- `GET /openapi.json` - machine-readable API contract.

## Run Tests

```bash
pytest -v
```
## Training-program attribution

This project was completed as part of a training program delivered by **SDAIA Academy** via Learning Space.

Training-program reference: [SDAIA Academy on GitHub](https://github.com/SDAIAAcademy).
