from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.database import get_db


# Initialize FastAPI application
app = FastAPI(
    title="School Management System",
    description="REST API for School Management",
    version="1.0.0"
)

# Allow local React frontend to access the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Home API
@app.get("/", tags=["Home"])
def home():
    return {
        "message": "Welcome to School Management System",
        "version": "1.0.0"
    }


# Health check API
@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy"
    }


# Database health check
@app.get("/health/db", tags=["Health"])
def database_health(
    db: Session = Depends(get_db)
):

    try:
        # Execute a simple SQL query
        db.execute(text("SELECT 1")).scalar_one()

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        ) from None

    return {
        "database": "connected"
    }