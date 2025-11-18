from fastapi import FastAPI
from app.config import settings
from app.routers import health, predictions

app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description="Machine Learning service per predizioni climatiche"
)

# Include routers
app.include_router(health.router)
app.include_router(predictions.router)

@app.get("/")
def root():
    return {
        "message": "Climate ML Service",
        "version": settings.api_version,
        "environment": settings.env
    }
