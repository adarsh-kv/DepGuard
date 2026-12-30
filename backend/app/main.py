
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError

from app.api.analysis import router as analysis_router
from app.api.upload import router as upload_router
from app.core.database import test_database_connection

app = FastAPI(
    title="DepGuard API",
    description=(
        "AI-Powered Software Dependency Analysis "
        "and Failure Prediction System"
    ),
    version="1.0.0",
)

# Allow requests from the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analysis_router)
app.include_router(upload_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to DepGuard API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "DepGuard",
    }


@app.get("/health/database")
def database_health_check():
    try:
        test_database_connection()

        return {
            "status": "healthy",
            "database": "connected",
            "database_name": "depguard_db",
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed.",
        )
