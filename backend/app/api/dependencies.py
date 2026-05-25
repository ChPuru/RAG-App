from app.db.session import SessionLocal
from fastapi import Header, HTTPException

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(user_id: str = Header("dummy-user-id")):
    # A mock authentication dependency. In production, this would verify a JWT.
    if not user_id:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return user_id
