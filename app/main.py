from fastapi import FastAPI

from app.routers import auth, vehicles, stations, admin, reservations

app = FastAPI(
    title="Pluggo",
    description="EV Charging Station Booking API"
)

@app.get("/api/v1/health")
def health_check():
    return {"status": "ok"}

@app.get("/")
def root():
    return {
        "name": "Pluggo",
        "description": "EV Charging Reservation API",
        "docs": "/docs",
        "status": "online"
    }


app.include_router(auth.router)
app.include_router(vehicles.router)
app.include_router(stations.router)
app.include_router(admin.router)
app.include_router(reservations.router)