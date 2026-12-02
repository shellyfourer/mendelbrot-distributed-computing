import { Viewport } from "./state.js";

const API_URL = "http://localhost:8000/api/renders";

// Snake case converter
export interface RenderRequest {
  x_min: number;
  x_max: number;
  y_min: number;
  y_max: number;
  width: number;
  height: number;
  max_iterations: number;
}

// Matches the backend Tile
export interface Tile {
  x0: number;
  y0: number;
  w: number;
  h: number;
  x_min: number;
  y_max: number;
  step_x: number;
  step_y: number;
  max_iter: number;
}

// Matches the backend RenderResponse schema
export interface RenderResponse {
  status: string;
  message: string;
  coordinates: RenderRequest;
  tileList: Tile[];
}

export async function sendRenderRequest(
  viewport: Viewport,
  width: number,
  height: number,
  maxIterations: number,
): Promise<RenderResponse> {
  const payload: RenderRequest = {
    x_min: viewport.xMin,
    x_max: viewport.xMax,
    y_min: viewport.yMin,
    y_max: viewport.yMax,
    width: Math.round(width),
    height: Math.round(height),
    max_iterations: Math.round(maxIterations),
  };

  const response = await fetch(API_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(`Render request failed: ${response.status}`);
  }

  return (await response.json()) as RenderResponse;
}
