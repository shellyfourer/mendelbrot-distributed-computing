// The coordinate edges of the image currently shown on the canvas.
export interface Viewport {
  xMin: number;
  xMax: number;
  yMin: number;
  yMax: number;
}

// The Mandelbrot set always lives at these fixed coordinates in the complex plane
// (roughly x in [-2, 0.25], y in [-1.12, 1.12]), padded here to [-2.5, 1.0] x [-1.25, 1.25].
// Even though the first image is cached (assets/placeholder.png), we need to know its edges
// so the axes and the first drag-to-zoom can calculate the new coordinates to send to the backend.
export const state: { viewport: Viewport; maxIterations: number } = {
  viewport: {
    xMin: -2.5,
    xMax: 1.0,
    yMin: -1.25,
    yMax: 1.25,
  },
  // Default loop limit per pixel sent to the backend (higher = sharper edges when zooming in,
  // and ensures a valid starting value before the user types their own number).
  maxIterations: 100,
};
