from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.database import init_db
from app.api.routes import router as api_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize Database
    print("Startup: Initializing Database...")
    await init_db()
    print("Startup: Database initialized.")
    yield
    # Shutdown
    print("Shutdown: Cleaning up...")

app = FastAPI(
    title="GitHub Profile Analyzer",
    description="Bridge service between GitHub API and local DB.",
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(api_router)

@app.get("/")
async def root():
    return {"message": "Welcome to the GitHub Profile Analyzer API. Visit /docs for Swagger UI."}
