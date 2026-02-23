from sqlalchemy.orm import Session
from models.user import User
from app.core.security import get_password_hash

def create_user(db: Session, email: str, password: str, role: str = "user"):
    hashed = get_password_hash(password)
    user = User(email=email, hashed_password=hashed, role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user