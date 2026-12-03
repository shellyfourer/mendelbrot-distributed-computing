from fastapi import APIRouter
from src.coordinator.services.tilingService import TilingService
from src.coordinator.schemas.render import RenderRequest, RenderResponse

router = APIRouter(prefix="/api/renders", tags=["renders"])


tiling_service = TilingService()   # default is 8x8 tiles


@router.post("/", response_model=RenderResponse)
async def create_render(coordinates: RenderRequest):
    tile_list = tiling_service.split_tasks(coordinates)

    return RenderResponse(
        status="received",
        message="Coordinates successfully received by the coordinator.",
        coordinates=coordinates,
        tileList=tile_list,
        coordinates=coordinates,
    )
