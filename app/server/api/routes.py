# app/server/api/routes.py
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from pydantic import BaseModel
from typing import List
from app.server.api.auth import (
    authenticate_user,
    create_access_token,
    Token,
    User,
    create_user,
    update_user,
    delete_user,
    get_user,
    get_current_user, SECRET_KEY
)
from app.server.ingestion.ingest import ingest_folder
from app.server.vectorstore.store import ChromaStore
from app.server.rag.prompt_manager import build_prompt
from app.server.rag.gemini_adapter import gemini_generate_rest, gemini_generate_stream
from app.server.embeddings.embedder import embedder
from fastapi.security import OAuth2PasswordRequestForm
import os
from app.server.utils.pdf_to_markdown_and_embed import pdf_to_markdown_pages , create_page_embeddings_from_directory , query_top_k_chunks
from datetime import datetime, timezone
from app.server.db.user_db import get_user_by_email, list_all_users
from pathlib import Path
from app.server.config import configDict
from jose import JWTError, jwt
import app.server.config as serverconfig
from app.server.api.usermanagement import UserInfo
from fastapi.responses import StreamingResponse

SECRET_KEY = configDict.get('security').get('secret_key')
router = APIRouter()


class IngestResponse(BaseModel):
    files_indexed: int
    chunks_added: int
    chroma_persist_dir: str


class QueryRequest(BaseModel):
    question: str
    top_k: int = 4








@router.post("/ingest", response_model=IngestResponse)
def ingest():
    res = ingest_folder()
    return res


@router.post("/upload_user_data")
def upload_user_data(
    resume: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    # Build paths using pathlib
    data_dir = Path(__file__).parent.parent.parent / "data" / current_user.username
    markdown_dir = data_dir / "resume"
    data_dir.mkdir(parents=True, exist_ok=True)
    markdown_dir.mkdir(parents=True, exist_ok=True)
    resume_path = data_dir / resume.filename
    resume_path.write_bytes(resume.file.read())
    # Convert PDF to markdown pages
    markdown_pages = pdf_to_markdown_pages(str(resume_path), str(markdown_dir))
    # Create vector store for user
    create_page_embeddings_from_directory(markdown_pages,collection_name=f"user_{current_user.username}")
    return {"message": "User data uploaded and indexed"}

@router.post("/query")
def query(req: QueryRequest, current_user: User = Depends(get_current_user)):
    store = ChromaStore(collection_name=f"user_{current_user.username}")
    # q_emb = embedder.embed_query(req.question)
    results = query_top_k_chunks(store, req.question, k=req.top_k)
    prompt = build_prompt(req.question, results)
    try:
        gemini_resp = gemini_generate_rest(prompt)
        return {"results": results, "gemini": gemini_resp}
    except Exception as e:
        return {"results": results, "error": str(e)}


@router.post("/query_sse")
def query_sse(req: QueryRequest, current_user: User = Depends(get_current_user)):
    store = ChromaStore(collection_name=f"user_{current_user.username}")
    results = query_top_k_chunks(store, req.question, k=req.top_k)
    prompt = build_prompt(req.question, results)
    def event_stream():
        try:
            for chunk in gemini_generate_stream(prompt):
                yield f"data: {chunk}\n\n"
        except Exception as e:
            yield f"data: Error: {str(e)}\n\n"
    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.get("/resume")
def resume_meta(current_user: User = Depends(get_current_user)):
    store = ChromaStore(collection_name=f"user_{current_user.email}")
    return {"num_chunks": store.count()}


@router.get("/health")
def health():
    return {"status": "ok"}
