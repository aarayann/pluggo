from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from app.routers import auth, vehicles, stations, admin, reservations

app = FastAPI(
    title="Pluggo",
    description="EV Charging Station Booking API"
)

@app.get("/api/v1/health")
def health_check():
    return {"status": "ok"}

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")

app.include_router(auth.router)
app.include_router(vehicles.router)
app.include_router(stations.router)
app.include_router(admin.router)
app.include_router(reservations.router)