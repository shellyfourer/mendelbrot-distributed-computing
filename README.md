# Distributed Mandelbrot

A system that renders the Mandelbrot set by splitting the work across multiple machines, built to demonstrate **secure distributed computing**. The user sees a Mandelbrot image in the browser, drags a box to zoom into a region, and the system recomputes that region across several workers and returns a new image.

> **Status: work in progress.** The frontend talks to the coordinator, and the coordinator splits each request into tiles and returns them. Workers, the Dask integration, result verification, persistence and the security layer are not built yet. See [Current status](#current-status).

## Why Mandelbrot

It is heavy to compute, splits into fully independent pieces (every pixel has its own iteration chain), and is deterministic, so a result can be verified. That makes it a good workload for studying how to distribute calculations safely, quickly and accurately.

Each pixel is one point `c` on the complex plane, and the iteration `z = z² + c` (starting from `z = 0`) runs until `|z|` exceeds 2 or the maximum number of iterations is reached. The iteration count becomes the pixel's colour.

## Architecture

```text
Browser (vanilla TypeScript)
   │  POST /api/renders
   ▼
Reverse proxy (HTTPS)
   ▼
Coordinator VM ── FastAPI ── splits region into tiles ── PostgreSQL (job/task state)
   │
   ▼  Dask scheduler (mutual TLS)
Worker VMs ── Dask workers + NumPy + C++ kernel (nanobind)
```

Request flow for one zoom:

1. The user drags a box; the frontend converts pixel corners to complex-plane coordinates.
2. The frontend sends the region, image size and `max_iterations` to the coordinator.
3. The coordinator validates it and splits the region into tiles (8 × 8 = 64 by default).
4. Tiles are dispatched to Dask workers, which compute iteration counts.
5. The coordinator verifies, stores and stitches the tiles into a PNG, and the frontend displays it.

Network isolation relies on OpenVPN, firewall segmentation and mutual TLS; only the reverse proxy is publicly reachable. The full design is in [`docs/`](docs/) (see *Distributed Mandelbrot Technical Design*).

## Repository layout

| Path | Contents | Status |
| --- | --- | --- |
| [`frontend/`](frontend/README.md) | Browser UI: canvas, drag-to-zoom, coordinate axes, API client | Partially implemented |
| [`coordinator/`](coordinator/README.md) | FastAPI service: request validation, tiling, returns the tile list (Dask dispatch planned) | Partially implemented |
| `worker/` | Dask worker with C++ kernel | Empty placeholder |
| `shared/` | Shared code and contracts | Empty placeholder |
| `docs/` | Research reports, project plan and technical design (PDF) | Complete |
| `.github/workflows/` | CI: `frontend-ci.yml` (build, lint/format check, unit tests) and `coordinator-ci.yml` (import check, Ruff, tests) | Active |

## Quick start

Run the coordinator and the frontend side by side. The frontend calls `http://localhost:8000`, so use that port for the coordinator.

**1. Coordinator** (Python 3.11+, [uv](https://docs.astral.sh/uv/))

```bash
cd coordinator
cp .env.example .env        # then set CORS_ORIGINS in .env to your local host and IP
uv sync --extra dev
uv run uvicorn coordinator.main:app --reload
```

**2. Frontend** (Node 22+, [pnpm](https://pnpm.io/) 10)

```bash
cd frontend
pnpm install
pnpm build                  # compiles TypeScript to dist/
pnpm dev                    # serves the frontend locally
```

Open the local address printed by `pnpm dev`, drag a box on the canvas, then press **SUBMIT**. At this stage the coordinator echoes the request and returns the 64 tiles it split the region into (see the browser console); no image is computed yet.

Details, scripts and tests are in each component's README.

## Current status

Done:

- Frontend canvas with placeholder image, axes overlay, cursor coordinates and drag-to-zoom selection.
- Frontend API client and the `POST /api/renders` endpoint with strict request validation and CORS.
- Tiling service that splits a render request into 64 tiles; the endpoint returns the tile list and the frontend receives it.
- CI for the frontend and the coordinator; unit tests for the coordinate conversion, the endpoint (including the tiles) and the tiling service.

Not done yet:

- Dask scheduler integration and the worker VMs (C++ kernel via nanobind).
- Job and task persistence in PostgreSQL, result verification and retries.
- Returning and displaying the rendered image; WebSocket progress updates.
- OpenVPN, mutual TLS and the reverse proxy.

## Workflow

- `main` is the stable branch; day-to-day work is merged through `dev`.
- Feature branches are named `feat/<name>` and merged by pull request.
- Commits follow Conventional Commits, e.g. `feat(frontend): ...`, `chore(coordinator): ...`.