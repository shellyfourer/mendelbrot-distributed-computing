import { drawAxis } from "./canvas.js";
import { Viewport } from "./types.js";

const viewport: Viewport = { xMin: -2.5, xMax: 1, yMin: -1.25, yMax: 1.25 };

const baseCanvas = document.getElementById("mandelbrot-renderer") as HTMLCanvasElement;

const overlay = document.createElement("canvas");
overlay.width = 800;
overlay.height = 600;
overlay.classList.add("canvas-overlay");
baseCanvas.parentElement!.appendChild(overlay);

const ctx = overlay.getContext("2d")!;
drawAxis(ctx, viewport, 800, 600);
