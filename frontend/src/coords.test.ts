import { pixelToValue } from "./coords.js";

describe("pixelToValue", () => {
  it("returns xMin when pixel is 0", () => {
    expect(pixelToValue(0, 800, -2.5, 1)).toBe(-2.5);
  });

  it("returns xMax when pixel is at the right edge", () => {
    expect(pixelToValue(800, 800, -2.5, 1)).toBe(1);
  });

  it("returns approximately 0 when pixel is at the axis position", () => {
    expect(pixelToValue(571, 800, -2.5, 1)).toBeCloseTo(0, 1);
  });

  it("returns yMin when pixel is at the top edge", () => {
    expect(pixelToValue(0, 600, -1.25, 1.25)).toBe(-1.25);
  });

  it("returns yMax when pixel is at the bottom edge", () => {
    expect(pixelToValue(600, 600, -1.25, 1.25)).toBe(1.25);
  });

  it("returns 0 when pixel is exactly at center for a symmetric range", () => {
    expect(pixelToValue(300, 600, -1.25, 1.25)).toBe(0);
  });
});
