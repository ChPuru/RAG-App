import fitz  # PyMuPDF
from app.rag.chunking import chunk_text
from app.rag.embeddings import get_embeddings
from app.db.models import Document, DocumentChunk
from sqlalchemy.orm import Session
import os

def process_pdf(db: Session, document_id: str, file_path: str):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        return
        
    try:
        # Extract text using PyMuPDF
        pdf = fitz.open(file_path)
        all_chunks = []
        
        for page_num in range(len(pdf)):
            page = pdf[page_num]
            text = page.get_text()
            if text.strip():
                page_chunks = chunk_text(text)
                for i, chunk in enumerate(page_chunks):
                    all_chunks.append({
                        "content": chunk,
                        "page_number": page_num + 1,
                        "chunk_index": i
                    })
                    
        # Batch embeddings for performance
        batch_size = 100
        for i in range(0, len(all_chunks), batch_size):
            batch = all_chunks[i:i+batch_size]
            embeddings = get_embeddings([b["content"] for b in batch])
            
            db_chunks = []
            for j, b in enumerate(batch):
                db_chunks.append(DocumentChunk(
                    document_id=document_id,
                    content=b["content"],
                    page_number=b["page_number"],
                    chunk_index=b["chunk_index"],
                    embedding=embeddings[j]
                ))
            db.add_all(db_chunks)
            db.commit()
            
        doc.status = "completed"
        db.commit()
    except Exception as e:
        db.rollback()
        doc.status = "failed"
        db.commit()
        raise e
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)
