# Mandelbrot Coordinator

The coordinator is the backend entry point of the distributed Mandelbrot project. It accepts render requests from the [frontend](../frontend/README.md), validates them, and splits the requested region into tiles that will be computed by Dask workers.

Built with Python, FastAPI and Dask Distributed.

> **Status:** the HTTP API, validation, CORS and the tiling service are implemented, and the render endpoint returns the tile list. Dispatching tiles to Dask, persistence, result verification and image assembly are not yet.

## Technologies

- **Python 3.11+**
- **uv** – package and project management
- **FastAPI** + **Uvicorn** – API and ASGI server
- **Pydantic** / **pydantic-settings** – validation and configuration
- **Dask Distributed** – planned task scheduling (declared dependency, not yet used)
- **Pytest** + **HTTPX** – tests
- **Ruff** – linting and formatting (enforced in CI)

## Prerequisites

- Python 3.11 or newer
- [uv](https://docs.astral.sh/uv/getting-started/installation/)

## Setup

```bash
cd coordinator
cp .env.example .env      # PowerShell: Copy-Item .env.example .env
uv sync --extra dev
```

`uv sync` creates `.venv` and installs the dependencies from `pyproject.toml`.

### Configuration

Settings are read from environment variables or `coordinator/.env` (see `src/coordinator/core/config.py`).

| Variable | Required | Description |
| --- | --- | --- |
| `CORS_ORIGINS` | Yes | JSON list of origins allowed to call the API |

There is no default, so the app will not start without it. Set it in `.env` to your local host and IP (the address the frontend is served from).

`.env` is git-ignored; `.env.example` is the template.

## Running

```bash
uv run uvicorn coordinator.main:app --reload --port 8000
```

The frontend expects the API on port 8000.

- API: http://127.0.0.1:8000
- Interactive docs (Swagger): http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## API

### `GET /health`

Returns `{"status": "healthy"}`.

### `POST /api/renders`

Receives a render request, splits it into tiles and returns them. Unknown fields are rejected and types are validated (HTTP 422 on failure).

Request body:

| Field | Type | Description |
| --- | --- | --- |
| `x_min`, `x_max` | float | Real-axis bounds of the region |
| `y_min`, `y_max` | float | Imaginary-axis bounds of the region |
| `width`, `height` | int | Output image size in pixels |
| `max_iterations` | int | Iteration limit per pixel |

```json
{
  "x_min": -0.75,
  "x_max": -0.25,
  "y_min": 0.1,
  "y_max": 0.6,
  "width": 1920,
  "height": 1080,
  "max_iterations": 500
}
```

Current response (`200`): the request is acknowledged and the tiles are returned, but nothing is computed yet. `tileList` holds 64 tiles (8 × 8); one is shown here.

```json
{
  "status": "received",
  "message": "Coordinates successfully received by the coordinator.",
  "coordinates": { "x_min": -0.75, "x_max": -0.25, "y_min": 0.1, "y_max": 0.6, "width": 1920, "height": 1080, "max_iterations": 500 },
  "tileList": [
    { "x0": 0, "y0": 0, "w": 240, "h": 135, "x_min": -0.75, "y_max": 0.6, "step_x": 0.00026, "step_y": 0.00046, "max_iter": 500 }
  ]
}
```

The technical design plans `202 Accepted` with a `render_id` once jobs are persisted and dispatched.

Routes are written without a trailing slash (`/api/renders`, following REST conventions). A request to `/api/renders/` is redirected (307) to the slash-less URL, so clients should use the slash-less form.

CORS allows `GET` and `POST` with the `Content-Type` header from the configured origins.

## Tiling

`TilingService.split_tasks(request)` divides the image into a grid (default 8 × 8 = 64 tiles) and returns a list of `Tile` objects. The render endpoint calls it and returns the result as `tileList`. Each tile carries everything a worker needs to compute its pixels without receiving a list of points:

| Field | Meaning |
| --- | --- |
| `x0`, `y0`, `w`, `h` | Tile position and size in pixels (integer division keeps tiles contiguous and covering the whole image) |
| `x_min`, `y_max` | Complex-plane coordinate of the image's top-left corner |
| `step_x`, `step_y` | Complex-plane distance per pixel: `(x_max - x_min) / width`, `(y_max - y_min) / height` |
| `max_iter` | Iteration limit |

A worker computes the point for pixel `(px, py)` as `c_x = x_min + px * step_x` and `c_y = y_max - py * step_y` (screen rows go down, the imaginary axis goes up).

## Project structure

```text
coordinator/
├── src/coordinator/
│   ├── main.py              # FastAPI app, CORS, /health
│   ├── api/renders.py       # POST /api/renders
│   ├── schemas/
│   │   ├── render.py        # RenderRequest / RenderResponse
│   │   └── tile.py          # Tile
│   ├── services/
│   │   └── tiling_service.py # Splits a request into tiles
│   └── core/config.py       # Settings (CORS_ORIGINS)
├── tests/
│   ├── test_renders.py      # Endpoint tests (including the returned tiles)
│   └── test_tiling_service.py
├── pyproject.toml           # Dependencies and tool configuration
├── .env.example
└── README.md
```

## Development

```bash
uv run pytest                     # tests
uv run ruff check .               # lint
uv run ruff check . --fix         # auto-fix
uv run ruff format .              # format
```

Add or remove dependencies with `uv add <package>` / `uv remove <package>`, then `uv sync --extra dev`.

CI (`.github/workflows/coordinator-ci.yml`) installs the project on Python 3.12 and runs an import check, `ruff check`, `ruff format --check` and `pytest`. It reads `CORS_ORIGINS` from a GitHub repository variable of the same name, so that variable must be set.

`*.lock` files are git-ignored in this repository, so `uv.lock` is not committed and each developer resolves dependencies locally from the version ranges in `pyproject.toml`.

### Known issues

- `test_tiling_service.py` only prints the result; it has no assertions yet (the tile contents are asserted in `test_renders.py`).
- The response field `tileList` is camelCase, while every other field is snake_case.

## Roadmap

- Dask scheduler integration and dispatch of tiles to workers.
- Persistence of jobs and tasks (PostgreSQL).
- Result verification, retries and failure recovery.
- Assembling tiles into an image and returning it to the frontend; progress over WebSocket.
- Mutual TLS toward the Dask scheduler and workers.
