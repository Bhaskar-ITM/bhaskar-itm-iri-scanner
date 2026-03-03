from passlib.context import CryptContext
from sqlalchemy.orm import Session
from models import User
import secrets

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class AuthService:
    @staticmethod
    def hash_password(password: str) -> str:
        return pwd_context.hash(password)
    
    @staticmethod
    def verify_password(plain: str, hashed: str) -> bool:
        return pwd_context.verify(plain, hashed)
    
    @staticmethod
    def create_user(db: Session, username: str, password: str) -> User:
        user = User(username=username, password_hash=AuthService.hash_password(password))
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    
    @staticmethod
    def authenticate_user(db: Session, username: str, password: str):
        user = db.query(User).filter(User.username == username).first()
        if not user or not AuthService.verify_password(password, user.password_hash):
            return None
        return user
    
    @staticmethod
    def generate_token(db: Session, user: User) -> str:
        token = secrets.token_urlsafe(32)
        user.token = token
        db.commit()
        return token
    
    @staticmethod
    def get_user_by_token(db: Session, token: str):
        return db.query(User).filter(User.token == token).first()
