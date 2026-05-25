from sqlalchemy.orm import Session
from sqlalchemy import text
from app.db.models import DocumentChunk
from app.rag.embeddings import get_embedding

def retrieve_relevant_chunks(db: Session, query: str, user_id: str, limit: int = 5):
    query_embedding = get_embedding(query)
    
    # Using pgvector cosine distance `<=>`
    # We join with Document to filter by user_id
    sql = text("""
        SELECT c.id, c.content, c.page_number, d.filename, 
               1 - (c.embedding <=> :embedding::vector) as similarity
        FROM document_chunks c
        JOIN documents d ON c.document_id = d.id
        WHERE d.user_id = :user_id
        ORDER BY c.embedding <=> :embedding::vector
        LIMIT :limit
    """)
    
    results = db.execute(sql, {
        "embedding": query_embedding,
        "user_id": user_id,
        "limit": limit
    }).fetchall()
    
    return [
        {
            "id": r.id,
            "content": r.content,
            "page_number": r.page_number,
            "filename": r.filename,
            "similarity": r.similarity
        }
        for r in results
    ]
