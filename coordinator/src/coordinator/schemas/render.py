from pydantic import BaseModel, ConfigDict


class RenderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    x_min: float
    x_max: float
    y_min: float
    y_max: float


class RenderResponse(BaseModel):
    status: str
    message: str
    coordinates: RenderRequest