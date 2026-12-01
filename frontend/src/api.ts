import { Viewport } from "./state.js";

// No trailing slash is the REST convention (main branch currently uses /api/renders/)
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

// Matches the backend RenderResponse schema
export interface RenderResponse {
  status: string;
  message: string;
  coordinates: RenderRequest;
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
