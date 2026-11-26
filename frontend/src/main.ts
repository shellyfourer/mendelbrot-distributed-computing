import { state } from "./state.js";
import { drawAxis } from "./canvas.js";
import { initSelection } from "./selection.js";

const canvas = document.getElementById("mandelbrot-renderer") as HTMLCanvasElement | null;
const iterationsInput = document.getElementById("max-iterations") as HTMLInputElement | null;
const renderButton = document.getElementById("render-button") as HTMLButtonElement | null;

if (canvas) {
  const img = new Image();
  img.onload = () => canvas.getContext("2d")?.drawImage(img, 0, 0, canvas.width, canvas.height);
  img.src = "./assets/placeholder.png";
}

if (iterationsInput && renderButton) {
  iterationsInput.value = String(state.maxIterations);
  renderButton.addEventListener("click", () => {
    state.maxIterations = Number(iterationsInput.value) || state.maxIterations;
  });
}

if (canvas) {
  const overlay = document.createElement("canvas");
  overlay.width = 800;
  overlay.height = 600;
  overlay.classList.add("canvas-overlay");
  canvas.parentElement!.appendChild(overlay);

  const ctx = overlay.getContext("2d")!;
  drawAxis(ctx, state.viewport, 800, 600);

  initSelection(
    overlay,
    () => state.viewport,
    (newViewport) => {
      state.viewport = newViewport;
      drawAxis(ctx, state.viewport, 800, 600);
      console.log("new viewport:", state.viewport);
    },
  );
}
