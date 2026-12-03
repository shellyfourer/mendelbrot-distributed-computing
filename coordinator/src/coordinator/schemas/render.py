from pydantic import BaseModel, ConfigDict

from coordinator.schemas.tile import Tile


class RenderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    x_min: float
    x_max: float
    y_min: float
    y_max: float
    width: int
    height: int
    max_iterations: int


class RenderResponse(BaseModel):
    status: str
    message: str
    coordinates: RenderRequest

    tileList: list[Tile]
