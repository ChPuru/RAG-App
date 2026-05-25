from app.rag.ingestion import process_pdf
from app.db.session import SessionLocal

async def ingest_document_task(ctx, document_id: str, file_path: str):
    db = SessionLocal()
    try:
        process_pdf(db, document_id, file_path)
    finally:
        db.close()

from app.core.config import settings
from arq.connections import RedisSettings

class WorkerSettings:
    functions = [ingest_document_task]
    redis_settings = RedisSettings.from_dsn(settings.REDIS_URL)
