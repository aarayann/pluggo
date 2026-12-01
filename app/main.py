from fastapi import FastAPI

app = FastAPI(
    title="Pluggo",
    description="EV Charging Station Booking API"
)

@app.get("/api/v1/health")
def health_check():
    return {"status": "ok"}