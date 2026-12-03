from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from coordinator.api.renders import router as renders_router
from coordinator.core.config import settings

app = FastAPI(
    title="Mandelbrot Coordinator",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

app.include_router(renders_router)


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
