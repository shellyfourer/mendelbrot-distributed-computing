
from fastapi import FastAPI

app = FastAPI(
    title="Mandelbrot Coordinator",
    description="API for coordinating distributed Mandelbrot computations.",
    version="0.1.0",
)
