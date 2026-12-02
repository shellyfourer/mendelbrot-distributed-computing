from fastapi import APIRouter

from coordinator.schemas.render import RenderRequest, RenderResponse

router = APIRouter(
    prefix="/api/renders",
    tags=["renders"]
)

@router.post("/", response_model=RenderResponse)
async def create_render(coordinates: RenderRequest):

    return RenderResponse(
        status="received",
        message="Coordinates successfully received by the coordinator.",
        coordinates=coordinates
    )
    