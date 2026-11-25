# mendelbrot-distributed-computing

# Mandelbrot Coordinator

The coordinator is the backend component of the Mandelbrot distributed computing project. It provides an API for managing and coordinating distributed Mandelbrot computations.

The backend is built with Python, FastAPI and Dask Distributed.

## Technologies

- **Python 3.11+** – Programming language.
- **uv** – Python package and project management.
- **FastAPI** – Backend API framework.
- **Uvicorn** – ASGI server for running the API.
- **Pydantic** – Data validation and settings management.
- **Dask Distributed** – Distributed computation and task scheduling.
- **Pytest** – Automated testing.
- **HTTPX** – HTTP client for API testing.
- **Ruff** – Python linting and formatting.

## Project Structure

```text
coordinator/
├── src/
│   └── coordinator/
│       ├── __init__.py
│       ├── main.py
│       ├── api/              # API endpoints and routing
│       ├── schemas/          # Request and response models
│       ├── services/         # Application logic
│       ├── infrastructure/   # External integrations and infrastructure
│       └── core/             # Core configuration and shared functionality
│
├── tests/                    # Automated tests
├── pyproject.toml            # Project configuration and dependencies
├── uv.lock                   # Locked dependency versions
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.11 or newer
- uv

Install uv on Windows using PowerShell:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Verify the installation:

```powershell
uv --version
```

## Installation

Clone the repository and navigate to the coordinator directory:

```powershell
cd coordinator
```

Install the project and its development dependencies:

```powershell
uv sync --extra dev
```

This automatically creates a virtual environment (`.venv`) and installs the dependencies specified in `pyproject.toml` and `uv.lock`.

## Running the Coordinator

Start the development server:

```powershell
uv run uvicorn coordinator.main:app --reload
```

The API will be available at:

- API: http://127.0.0.1:8000
- Interactive API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

The `--reload` option automatically restarts the server when source files change.

## Development

### Running tests

```powershell
uv run pytest
```

### Running Ruff

Check code quality:

```powershell
uv run ruff check .
```

Automatically fix supported linting issues:

```powershell
uv run ruff check . --fix
```

Format Python files:

```powershell
uv run ruff format .
```

### Managing dependencies

Add a dependency:

```powershell
uv add package-name
```

Remove a dependency:

```powershell
uv remove package-name
```

Synchronize the environment after dependency changes:

```powershell
uv sync --extra dev
```

## Dependency Management

Dependencies are managed using two files:

- `pyproject.toml` defines project metadata and dependency requirements.
- `uv.lock` records the exact resolved dependency versions to ensure consistent environments across developers.

Both files should be committed to Git.

Each developer maintains their own local `.venv` directory. Virtual environments and generated files are excluded from version control.

## Current Development Status

The initial project structure and Python development environment are established.

Planned development includes:

- FastAPI endpoint implementation.
- Request and response schema definitions.
- Mandelbrot computation orchestration.
- Dask scheduler integration.
- Distributed worker communication.
- Error handling and monitoring.
- Automated unit and integration tests.
