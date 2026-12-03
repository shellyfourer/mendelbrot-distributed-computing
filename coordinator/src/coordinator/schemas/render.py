from pydantic import BaseModel, ConfigDict
from src.coordinator.schemas.Tile import Tile
from typing import List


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

    tileList: List[Tile]