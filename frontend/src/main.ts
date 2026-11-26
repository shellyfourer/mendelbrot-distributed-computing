import { drawAxis } from "./canvas.js";
import { Viewport } from "./types.js";
import { initSelection } from "./selection.js";

let viewport: Viewport = { xMin: -2.5, xMax: 1, yMin: -1.25, yMax: 1.25 };

const baseCanvas = document.getElementById("mandelbrot-renderer") as HTMLCanvasElement;

const overlay = document.createElement("canvas");
overlay.width = 800;
overlay.height = 600;
overlay.classList.add("canvas-overlay");
baseCanvas.parentElement!.appendChild(overlay);

const ctx = overlay.getContext("2d")!;
drawAxis(ctx, viewport, 800, 600);

initSelection(
  overlay,
  () => viewport,
  (newViewport) => {
    viewport = newViewport;
    drawAxis(ctx, viewport, 800, 600);
    console.log("new viewport:", viewport);
  },
);
