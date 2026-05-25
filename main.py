"""
Main FastAPI application
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import os

from app.config import settings
from app.rag.hotel_rag import get_rag
from app.rag.hotel_rag import get_rag
import threading
import time
from pathlib import Path
import logging

# Create tables
from app.database.db import engine, Base, seed_sample_rooms
Base.metadata.create_all(bind=engine)
seed_sample_rooms()
from app.database.db import seed_sample_reservations
seed_sample_reservations()

# Initialize FastAPI app
app = FastAPI(
    title="Hotel Reservation Assistant",
    description="AI-powered hotel assistant with RAG and reservation management",
    version="1.0.0"
)

# Add CORS middleware
allowed_origins = [
    origin.strip()
    for origin in settings.ALLOWED_ORIGINS.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import API routes
from app.api.routes import router as api_router

# Include API routes
app.include_router(api_router)

# Initialize RAG/vector store at startup (loads or builds persistent index)
try:
    rag = get_rag()
except Exception:
    # Log and continue; endpoints will surface errors if RAG unavailable
    logging.getLogger(__name__).exception("Failed to initialize RAG engine at startup")


def _watch_pdf_and_reindex(pdf_path: str, poll_seconds: int = 30):
    """Background watcher that reindexes the PDF when it changes."""
    logger = logging.getLogger("pdf-watcher")
    last_mtime = None
    p = Path(pdf_path)
    while True:
        try:
            if p.exists():
                mtime = p.stat().st_mtime
                if last_mtime is None:
                    last_mtime = mtime
                elif mtime != last_mtime:
                    logger.info("Detected hotel PDF change, rebuilding index...")
                    try:
                        rg = get_rag()
                        rg.load_or_build_vector_store(pdf_path)
                        last_mtime = mtime
                        logger.info("Rebuild complete")
                    except Exception:
                        logger.exception("Error rebuilding vector store after PDF change")
        except Exception:
            logger.exception("Error watching PDF file")

        time.sleep(poll_seconds)


# Start background watcher thread for automatic reindexing if settings provided
try:
    if settings.REINDEX_POLL_SECONDS and settings.DOCUMENT_PATH:
        watcher = threading.Thread(
            target=_watch_pdf_and_reindex,
            args=(settings.DOCUMENT_PATH, settings.REINDEX_POLL_SECONDS),
            daemon=True,
            name="pdf-reindex-watcher",
        )
        watcher.start()
except Exception:
    logging.getLogger(__name__).exception("Failed to start PDF watcher thread")


@app.on_event("startup")
async def load_hotel_knowledge():
    """Load or rebuild the persistent hotel knowledge index at startup."""
    get_rag()


@app.get("/")
async def root():
    """Serve the main UI"""
    if os.path.exists("./index.html"):
        return FileResponse("./index.html", media_type="text/html")
    else:
        return {
            "message": "Hotel Reservation Assistant",
            "docs": "/docs",
            "api_base": "/api"
        }


@app.get("/index.html")
async def index():
    """Serve the index page"""
    if os.path.exists("./index.html"):
        return FileResponse("./index.html", media_type="text/html")
    else:
        return {"error": "index.html not found"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
