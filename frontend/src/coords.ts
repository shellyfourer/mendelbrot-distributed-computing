//we need to get the coordinates the user picked, we do that by converting pixels into complex plane values
//inverse of linear interpolation done to get the axis drawings in canvas.ts

export function pixelToValue(px: number, canvasSize: number, min: number, max: number): number {
  return min + (px / canvasSize) * (max - min);
}
