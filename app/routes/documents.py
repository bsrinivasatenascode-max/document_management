from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, BackgroundTasks, Query
from sqlalchemy.orm import Session
from typing import List
import os
from datetime import datetime
from app.core.database import get_db
from app.core.dependencies import get_current_active_user, get_current_admin_user
from app.models.user import User
from app.models.document import Document, DocumentStatus
from app.models.document_status_history import DocumentStatusHistory
from app.schemas.document import DocumentOut, DocumentUpdateStatus, DocumentFilterParams, DocumentWithHistory
from app.utils.file_utils import validate_file, save_upload_file
from app.utils.background_tasks import log_approval
from app.core.config import settings

router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post("/upload", response_model=DocumentOut)
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    validate_file(file.filename, file.size)
    file_path = await save_upload_file(file, settings.UPLOAD_DIR, current_user.id)
    document = Document(
        filename=file.filename,
        file_path=file_path,
        uploaded_by=current_user.id,
        status=DocumentStatus.PENDING
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    return document

@router.get("/my-documents", response_model=List[DocumentOut])
def list_my_documents(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    limit: int = Query(10, ge=1),
    offset: int = Query(0, ge=0)
):
    documents = db.query(Document).filter(Document.uploaded_by == current_user.id).offset(offset).limit(limit).all()
    return documents

@router.get("/{document_id}", response_model=DocumentOut)
def get_document(
    document_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    if current_user.role != "admin" and document.uploaded_by != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
    return document

# Admin endpoints
@router.get("/admin/all", response_model=List[DocumentOut])
def list_all_documents(
    filters: DocumentFilterParams = Depends(),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    query = db.query(Document)
    if filters.status:
        query = query.filter(Document.status == filters.status)
    if filters.start_date:
        query = query.filter(Document.created_at >= filters.start_date)
    if filters.end_date:
        query = query.filter(Document.created_at <= filters.end_date)
    if filters.filename:
        query = query.filter(Document.filename.ilike(f"%{filters.filename}%"))
    documents = query.offset(filters.offset).limit(filters.limit).all()
    return documents

@router.patch("/admin/{document_id}/status", response_model=DocumentOut)
def update_document_status(
    document_id: int,
    status_update: DocumentUpdateStatus,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    
    old_status = document.status
    document.status = status_update.status
    db.add(document)
    
    history = DocumentStatusHistory(
        document_id=document.id,
        status=status_update.status,
        changed_by=current_user.id
    )
    db.add(history)
    db.commit()
    
    if status_update.status == DocumentStatus.APPROVED:
        background_tasks.add_task(log_approval, document.id, current_user.id)
    
    return document

@router.get("/admin/{document_id}/history", response_model=DocumentWithHistory)
def get_document_history(
    document_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    history = db.query(DocumentStatusHistory).filter(DocumentStatusHistory.document_id == document_id).all()
    document.history = history
    return document