import { Viewport } from "./types.js";

export function drawAxis(
  ctx: CanvasRenderingContext2D,
  viewport: Viewport,
  width: number,
  height: number,
) {
  // linear interpolation maps complex plane coordinates to canvas pixels
  // the two axes always intersect at (0, 0) on the complex plane
  // we use interpolation to find where (0, 0) falls in pixels for the current viewport

  // pixel x position of the imaginary axis (vertical line where x=0 on the complex plane)
  const xCoordinate = ((0 - viewport.xMin) / (viewport.xMax - viewport.xMin)) * width;

  // pixel y position of the real axis (horizontal line where y=0 on the complex plane)
  const yCoordinate = ((0 - viewport.yMin) / (viewport.yMax - viewport.yMin)) * height;

  ctx.strokeStyle = "rgba(255, 255, 255, 0.5)";
  ctx.lineWidth = 1;
  ctx.font = "12px sans-serif";
  ctx.fillStyle = "rgba(255, 255, 255, 0.8)";

  // imaginary axis - vertical line
  ctx.beginPath();
  ctx.moveTo(xCoordinate, 0);
  ctx.lineTo(xCoordinate, height);
  ctx.stroke();

  // real axis - horizontal line
  ctx.beginPath();
  ctx.moveTo(0, yCoordinate);
  ctx.lineTo(width, yCoordinate);
  ctx.stroke();

  // boundary labels at the edges of the canvas
  ctx.fillText(viewport.xMin.toString(), 4, yCoordinate - 4);
  ctx.fillText(viewport.xMax.toString(), width - 24, yCoordinate - 4);
  ctx.fillText(viewport.yMin.toString(), xCoordinate + 4, height - 4);
  ctx.fillText(viewport.yMax.toString(), xCoordinate + 4, 12);
}
