# Mandelbrot Frontend

The browser UI of the distributed Mandelbrot project. It shows a Mandelbrot image on a canvas, lets the user drag a box to select a region, and sends that region to the [coordinator](../coordinator/README.md) as a render request.

Vanilla HTML, CSS and TypeScript (ES modules). There is no UI framework and no bundler: `tsc` compiles `src/` to `dist/`, and `index.html` loads `dist/main.js` directly.

## Features

- Placeholder image (`assets/placeholder.png`) drawn on the main canvas on load.
- Transparent overlay canvas drawing the real and imaginary axes, only where they fall inside the current viewport.
- Cursor coordinates (complex-plane values) shown next to the pointer.
- Drag-to-select: the selection box keeps the canvas 800:600 aspect ratio, and on release becomes the new viewport.
- **Max Iterations** input and a **SUBMIT** button that POSTs the current viewport to the coordinator.
- Receives the coordinator's response, including the list of tiles the region was split into (typed as `Tile` in `src/api.ts`).

Not implemented yet: using the tiles, displaying the rendered image returned by the cluster, progress updates, and error feedback in the UI (responses and errors are currently only logged to the console).

## Prerequisites

- Node.js 22+
- [pnpm](https://pnpm.io/) 10

## Getting started

```bash
pnpm install
pnpm build      # required before first run: index.html loads dist/main.js
pnpm dev        # serves the folder locally
```

Use `pnpm watch` in a second terminal to recompile on change.

The coordinator must be running on `http://localhost:8000` and must allow the frontend origin, otherwise the browser blocks the request. Set `CORS_ORIGINS` in `coordinator/.env` to your local host and IP.

## Scripts

| Command                             | Description                              |
| ----------------------------------- | ---------------------------------------- |
| `pnpm dev`                          | Serve the project locally                |
| `pnpm build`                        | Type-check and compile to `dist/`        |
| `pnpm watch`                        | Compile on change                        |
| `pnpm test`                         | Run unit tests (Vitest, jsdom)           |
| `pnpm test:e2e`                     | Run Playwright tests (see note below)    |
| `pnpm lint` / `pnpm lint:fix`       | ESLint                                   |
| `pnpm format` / `pnpm format:check` | Prettier                                 |
| `pnpm check`                        | ESLint and Prettier check (what CI runs) |
| `pnpm fix`                          | ESLint fix and Prettier write            |

CI (`.github/workflows/frontend-ci.yml`) runs `pnpm build`, `pnpm check` and `pnpm test` on every push and pull request.

> **Playwright:** `playwright.config.ts` expects tests in `e2e/` and a server on `http://localhost:5000`, but no e2e tests exist yet and the dev server uses a different port. Align the port when the first e2e test is added.

## Project structure

```text
frontend/
├── index.html              # Layout: canvas container, iteration input, submit button
├── styles/style.css
├── assets/placeholder.png  # Initial image shown before any render
├── src/
│   ├── main.ts             # Entry point: wires canvas, overlay, selection and submit
│   ├── state.ts            # Current viewport and max iterations
│   ├── coords.ts           # pixelToValue: pixel -> complex-plane conversion
│   ├── coords.test.ts      # Unit tests for coords
│   ├── canvas.ts           # drawAxis: axes drawn with linear interpolation
│   ├── selection.ts        # Drag-to-select overlay and cursor coordinates
│   └── api.ts              # sendRenderRequest + RenderRequest/RenderResponse/Tile types
├── dist/                   # Build output (git-ignored)
├── tsconfig.json
├── vitest.config.ts / vitest.setup.ts
├── playwright.config.ts
├── eslint.config.js / .prettierrc
└── sonar-project.properties
```

## How it works

**Viewport.** `state.ts` holds the complex-plane edges of the image on screen, starting at `x ∈ [-2.5, 1.0]`, `y ∈ [-1.25, 1.25]`. This is the area the placeholder image covers.

**Pixels to coordinates.** `pixelToValue(px, canvasSize, min, max)` is a linear interpolation: `min + (px / canvasSize) * (max - min)`. `canvas.ts` uses the inverse to place the axes, and `selection.ts` uses it to turn the dragged box into a new viewport.

**Render request.** `sendRenderRequest` POSTs JSON to `http://localhost:8000/api/renders`. The API base URL is a constant in `src/api.ts`.

```json
{
  "x_min": -2.5,
  "x_max": 1.0,
  "y_min": -1.25,
  "y_max": 1.25,
  "width": 800,
  "height": 600,
  "max_iterations": 100
}
```

The coordinator currently answers `{ "status": "received", "message": "...", "coordinates": { ... }, "tileList": [ ... ] }`, where each tile is `{ x0, y0, w, h, x_min, y_max, step_x, step_y, max_iter }`. The request fields are snake_case to match the backend schema (the list is `tileList`), so keep `RenderRequest`, `RenderResponse` and `Tile` in `src/api.ts` in sync with `coordinator/src/coordinator/schemas/`. The coordinator rejects unknown fields and wrong types with HTTP 422.

## Known limitations

- The selection box assumes a fixed 800×600 canvas and drags only left-to-right and top-to-bottom; dragging in other directions yields an inverted viewport.
- The viewport is updated locally on selection, but the image is not redrawn until the backend returns rendered output.
- The API URL is hard-coded.
