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

  ctx.clearRect(0, 0, width, height);
  ctx.strokeStyle = "rgba(255, 255, 255, 0.5)";
  ctx.lineWidth = 1;
  ctx.font = "12px sans-serif";
  ctx.fillStyle = "rgba(255, 255, 255, 0.8)";

  // imaginary axis - only draw if x=0 is within the visible viewport
  if (xCoordinate >= 0 && xCoordinate <= width) {
    ctx.beginPath();
    ctx.moveTo(xCoordinate, 0);
    ctx.lineTo(xCoordinate, height);
    ctx.stroke();
  }

  // real axis - only draw if y=0 is within the visible viewport
  if (yCoordinate >= 0 && yCoordinate <= height) {
    ctx.beginPath();
    ctx.moveTo(0, yCoordinate);
    ctx.lineTo(width, yCoordinate);
    ctx.stroke();
  }

  const labelY = yCoordinate >= 0 && yCoordinate <= height ? yCoordinate - 4 : height / 2;
  const labelX = xCoordinate >= 0 && xCoordinate <= width ? xCoordinate + 4 : width / 2;

  ctx.fillText(viewport.xMin.toString(), 4, labelY);
  ctx.fillText(viewport.xMax.toString(), width - 28, labelY);
  ctx.fillText(viewport.yMax.toString(), labelX, 12);
  ctx.fillText(viewport.yMin.toString(), labelX, height - 4);
}
