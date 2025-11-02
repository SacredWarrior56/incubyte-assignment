"""Main FastAPI application."""
from fastapi import FastAPI
# Routes will be imported in GREEN phase
# from app.routes import auth

app = FastAPI(title="Sweet Shop Management System", version="1.0.0")

# Register routes (will be uncommented in GREEN phase)
# app.include_router(auth.router, prefix="/api/auth", tags=["auth"])

