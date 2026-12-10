from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.auth import router as auth_router
from backend.api.profile import router as profile_router
from backend.api.tracker import router as tracker_router


app = FastAPI(
    title="CycleCare API",
    description="CycleCare backend services",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(tracker_router)


@app.get("/")
def root():
    return {"message": "CycleCare API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
