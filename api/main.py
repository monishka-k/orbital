from fastapi import FastAPI


app = FastAPI(
    title="ORBITAL API",
    description="API for exploring satellites orbiting Earth.",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to ORBITAL API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/satellites")
def get_satellites():
    return {
        "message": "Satellite catalogue integration coming soon",
        "status": "not_connected"
    }