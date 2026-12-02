from pydantic import BaseModel, ConfigDict


class Tile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    x0: int
    y0: int
    w: int
    h: int
    x_min: float
    y_max: float
    step_x: float
    step_y: float
    max_iter: int
