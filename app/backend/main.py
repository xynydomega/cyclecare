from fastapi import FastAPI

app = FastAPI(
    title="CycleCare API",
    description="CycleCare backend services",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "CycleCare API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
