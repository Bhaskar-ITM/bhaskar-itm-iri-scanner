from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from sqlalchemy import text

router = APIRouter(prefix="/health", tags=["health"])

@router.get("")
def health_check():
    """Basic health check"""
    return {
        "status": "healthy",
        "service": "IRI Scanner API",
        "version": "2.0.0"
    }

@router.get("/db")
def database_health(db: Session = Depends(get_db)):
    """Database health check"""
    try:
        db.execute(text("SELECT 1"))
        return {
            "status": "healthy",
            "database": "connected"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }
