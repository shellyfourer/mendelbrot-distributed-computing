from src.coordinator.schemas.render import RenderRequest
from src.coordinator.schemas.tile import Tile


class TilingService:
    def __init__(self, cols: int = 8, rows: int = 8):
        self._cols = cols
        self._rows = rows

    def split_tasks(self, request: RenderRequest) -> list[Tile]:
        step_x = (request.x_max - request.x_min) / request.width
        step_y = (request.y_max - request.y_min) / request.height
        tiles: list[Tile] = []
        for j in range(self._rows):
            for i in range(self._cols):
                x0 = i * request.width // self._cols
                x1 = (i + 1) * request.width // self._cols
                y0 = j * request.height // self._rows
                y1 = (j + 1) * request.height // self._rows

                tiles.append(
                    Tile(
                        x0=x0,
                        y0=y0,
                        w=x1 - x0,
                        h=y1 - y0,
                        x_min=request.x_min,
                        y_max=request.y_max,
                        step_x=step_x,
                        step_y=step_y,
                        max_iter=request.max_iterations,
                    )
                )
        return tiles
