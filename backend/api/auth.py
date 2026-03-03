from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from database import get_db
from schemas import UserCreate
from services import AuthService

router = APIRouter(prefix="", tags=["auth"])

@router.post("/register")
def register(payload: UserCreate, db: Session = Depends(get_db)):
    try:
        AuthService.create_user(db, payload.username, payload.password)
        return {"msg": "registered"}
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="User exists")

@router.post("/token")
def token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = AuthService.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Invalid credentials")
    token = AuthService.generate_token(db, user)
    return {"access_token": token, "token_type": "bearer"}
