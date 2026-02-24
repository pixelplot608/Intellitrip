"""
IntelliTrip - AI-Driven Tourism Agent Planner.
FastAPI application entry point.
"""
from fastapi import FastAPI
from dotenv import load_dotenv
import os

load_dotenv()
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.api.routes import api_router

settings = get_settings()
# Must be a FastAPI instance (not a module) for uvicorn
app = FastAPI(title=settings.app_name, debug=settings.debug)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include router object, not module
app.include_router(api_router, prefix="/api")


@app.get("/")
def root():
    return {"app": settings.app_name, "status": "ok"}


@app.get("/health")
def health():
    return {"status": "healthy"}


# Ensure all models are loaded before table creation
from app.database import Base, engine
from app.schema_fix import run_schema_fix

Base.metadata.create_all(bind=engine)
run_schema_fix(engine)