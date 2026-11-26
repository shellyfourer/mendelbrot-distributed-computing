import { Viewport } from "./state.js";
import { pixelToValue } from "./coords.js"; //we need this to convert selected pixels into complex plane values
import { drawAxis } from "./canvas.js"; //we need this to redraw the axis when the user drags the selection

export function initSelection(
  overlay: HTMLCanvasElement,
  getViewport: () => Viewport, //this is the function that will get the current viewport
  onSelect: (newViewport: Viewport) => void,
): void {
  const ctx = overlay.getContext("2d")!;
  let startX = 0;
  let startY = 0;
  let isDragging = false;

  overlay.addEventListener("mousedown", (e) => {
    const rect = overlay.getBoundingClientRect(); //we need this to get the exact position of the canvas on the page

    //e.clientX - how many pixels from the left edge of the screen to the current mouse position
    //react.left - how many pixels from the left edge of the screen to the start of the canvas
    startX = e.clientX - rect.left;
    //same logic goes here
    startY = e.clientY - rect.top;
    //by subtracting we get the initial (X, Y) pixel position ON the canvas
    isDragging = true;
  });

  overlay.addEventListener("mousemove", (e) => {
    const rect = overlay.getBoundingClientRect();
    const currentX = e.clientX - rect.left;
    const currentY = e.clientY - rect.top;

    const v = getViewport();
    const coordX = pixelToValue(currentX, overlay.width, v.xMin, v.xMax).toFixed(3);
    const coordY = pixelToValue(currentY, overlay.height, v.yMin, v.yMax).toFixed(3);

    ctx.clearRect(0, 0, overlay.width, overlay.height);
    drawAxis(ctx, v, overlay.width, overlay.height);

    if (isDragging) {
      const width = currentX - startX;
      const height = width * (600 / 800);
      ctx.strokeStyle = "rgba(255, 255, 255, 0.8)";
      ctx.lineWidth = 1;
      ctx.strokeRect(startX, startY, width, height);
    }

    // show coordinates next to the cursor
    ctx.font = "12px sans-serif";
    ctx.fillStyle = "rgba(255, 255, 255, 0.9)";
    ctx.fillText(`${coordX}, ${coordY}`, currentX + 10, currentY - 10);
  });

  overlay.addEventListener("mouseup", (e) => {
    if (!isDragging) return;
    isDragging = false;

    const rect = overlay.getBoundingClientRect();
    const endX = e.clientX - rect.left;

    const width = endX - startX;
    const height = width * (600 / 800);

    const v = getViewport();
    const newViewport: Viewport = {
      xMin: pixelToValue(startX, overlay.width, v.xMin, v.xMax),
      xMax: pixelToValue(startX + width, overlay.width, v.xMin, v.xMax),
      yMin: pixelToValue(startY, overlay.height, v.yMin, v.yMax),
      yMax: pixelToValue(startY + height, overlay.height, v.yMin, v.yMax),
    };

    ctx.clearRect(0, 0, overlay.width, overlay.height);
    onSelect(newViewport);
  });
}
