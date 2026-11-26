from fastapi import APIRouter

router = APIRouter(
    prefix="/api/renders",
    tags=["renders"],
)


@router.post("/")
async def create_render(coordinates: dict):

    return {
        "status": "received",
        "message": "Coordinates successfully received by the coordinator.",
        "coordinates": coordinates,
    }
