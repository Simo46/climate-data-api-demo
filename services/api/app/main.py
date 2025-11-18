from fastapi import FastAPI
from app.routers import locations
from app.routers import measurements
from app.routers import predictions

app = FastAPI(title="Climate API")

# Include router
app.include_router(locations.router)
app.include_router(measurements.router)
app.include_router(predictions.router)

@app.get("/")
def root():
    return {"message": "Welcome to Climate API"}

@app.get("/health")
def health():
    return {"status": "healthy"}
