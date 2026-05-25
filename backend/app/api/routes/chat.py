from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.api.dependencies import get_db, get_current_user
from app.db.models import Thread, Message, MessageCitation, TelemetryLog, User
from app.rag.retrieval import retrieve_relevant_chunks
from app.rag.generator import generate_response
import time

router = APIRouter()

class ChatRequest(BaseModel):
    thread_id: str | None = None
    message: str

@router.post("/")
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    start_time = time.time()
    
    # Ensure user exists (for simple MVP)
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        user = User(id=user_id, email=f"{user_id}@example.com")
        db.add(user)
        db.commit()

    if request.thread_id:
        thread = db.query(Thread).filter(Thread.id == request.thread_id, Thread.user_id == user_id).first()
        if not thread:
            raise HTTPException(status_code=404, detail="Thread not found")
    else:
        thread = Thread(user_id=user_id, title=request.message[:50])
        db.add(thread)
        db.commit()
        db.refresh(thread)

    # Save user message
    user_msg = Message(thread_id=thread.id, role="user", content=request.message)
    db.add(user_msg)
    db.commit()

    # Get history
    history = db.query(Message).filter(Message.thread_id == thread.id).order_by(Message.created_at).all()
    # Exclude the current message we just added so generator has clean state of previous messages
    history_context = history[:-1] if len(history) > 1 else []

    # Retrieve context
    contexts = retrieve_relevant_chunks(db, request.message, user_id=user_id)

    # Generate response
    reply_text, telemetry_data = generate_response(request.message, history_context, contexts)

    # Save assistant message
    ai_msg = Message(thread_id=thread.id, role="assistant", content=reply_text)
    db.add(ai_msg)
    db.commit()
    db.refresh(ai_msg)

    # Save citations
    for ctx in contexts:
        citation = MessageCitation(message_id=ai_msg.id, document_chunk_id=ctx['id'])
        db.add(citation)
    
    db.commit()

    # Telemetry
    latency = int((time.time() - start_time) * 1000)
    log = TelemetryLog(
        user_id=user_id,
        thread_id=thread.id,
        prompt_tokens=telemetry_data['prompt_tokens'],
        completion_tokens=telemetry_data['completion_tokens'],
        latency_ms=latency,
        model=telemetry_data['model']
    )
    db.add(log)
    db.commit()

    return {
        "thread_id": thread.id,
        "message_id": ai_msg.id,
        "reply": reply_text,
        "citations": [{"filename": c['filename'], "page": c['page_number']} for c in contexts]
    }
