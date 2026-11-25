import { state } from "./state.js";

const canvas = document.getElementById("mandelbrot-renderer") as HTMLCanvasElement | null;
const iterationsInput = document.getElementById("max-iterations") as HTMLInputElement | null;
const renderButton = document.getElementById("render-button") as HTMLButtonElement | null;

if (canvas) {
  const ctx = canvas.getContext("2d");
  if (ctx) {
    const img = new Image();
    img.onload = () => ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
    img.src = "./assets/placeholder.png";
  }
}

if (iterationsInput && renderButton) {
  iterationsInput.value = String(state.maxIterations);
  renderButton.addEventListener("click", () => {
    state.maxIterations = Number(iterationsInput.value) || state.maxIterations;
  });
}
