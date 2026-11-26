from fastapi import FastAPI

from coordinator.api.renders import router as renders_router

app = FastAPI(
    title="Mandelbrot Coordinator",
    version="0.1.0",
)

app.include_router(renders_router)

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
