from fastapi import (
    FastAPI,
    Depends,
    HTTPException
)

from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.routers.student import router as student_router

from app.routers.auth import router as auth_router

# Initialize application
app = FastAPI(
    title="School Management System",
    description="REST API for School Management",
    version="1.0.0"
)


# Frontend CORS configuration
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


# Application health
@app.get("/health", tags=["Health"])
def health_check():

    return {
        "status": "healthy"
    }


# Database health
@app.get("/health/db", tags=["Health"])
def database_health(
    db: Session = Depends(get_db)
):

    try:

        db.execute(
            text("SELECT 1")
        ).scalar_one()

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        ) from None

    return {
        "database": "connected"
    }


# Register API routers
app.include_router(auth_router)
app.include_router(student_router)


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):

    errors = [
        {
            "loc": list(error["loc"]),
            "msg": error["msg"],
            "type": error["type"]
        }
        for error in exc.errors()
    ]

    return JSONResponse(
        status_code=422,
        content={"detail": errors}
    )


# Database exception handler
@app.exception_handler(SQLAlchemyError)
async def database_error(request, exc):

    return JSONResponse(
        status_code=503,
        content={
            "detail": "Database unavailable"
        }
    )
