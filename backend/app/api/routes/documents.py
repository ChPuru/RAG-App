from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.api.dependencies import get_db, get_current_user
from app.db.models import Document, User
from arq import create_pool
from arq.connections import RedisSettings
import shutil
import os

router = APIRouter()

@router.post("/")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    # Ensure dummy user exists for now
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        user = User(id=user_id, email=f"{user_id}@example.com")
        db.add(user)
        db.commit()

    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    # Create document record
    doc = Document(user_id=user_id, filename=file.filename, status="pending")
    db.add(doc)
    db.commit()
    db.refresh(doc)

    # Save file locally temporarily
    temp_dir = "/app/uploads"
    if not os.path.exists(temp_dir):
        os.makedirs(temp_dir)
            
    temp_path = os.path.join(temp_dir, f"{doc.id}.pdf")
    
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Dispatch to worker
    from app.core.config import settings
    redis = await create_pool(RedisSettings.from_dsn(settings.REDIS_URL))
    await redis.enqueue_job('ingest_document_task', doc.id, temp_path)

    return {"document_id": doc.id, "status": doc.status}

@router.get("/")
def list_documents(db: Session = Depends(get_db), user_id: str = Depends(get_current_user)):
    docs = db.query(Document).filter(Document.user_id == user_id).all()
    return [{"id": d.id, "filename": d.filename, "status": d.status, "created_at": d.created_at} for d in docs]
