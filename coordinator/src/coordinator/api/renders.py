from fastapi import APIRouter

from coordinator.schemas.render import RenderRequest, RenderResponse

router = APIRouter(
    prefix="/api/renders",
    tags=["renders"]
)

# NOTE: On the main branch this uses "/" (trailing slash); omitted here ONLY on the frontend-api branch.
@router.post("", response_model=RenderResponse)
async def create_render(coordinates: RenderRequest):

    return RenderResponse(
        status="received",
        message="Coordinates successfully received by the coordinator.",
        coordinates=coordinates
    )