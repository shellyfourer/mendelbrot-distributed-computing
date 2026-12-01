from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from coordinator.api.renders import router as renders_router

app = FastAPI(
    title="Mandelbrot Coordinator",
    version="0.1.0",
)

# NOTE: There is no CORS middleware on the main branch; this is ONLY on the frontend-api branch.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(renders_router)

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
