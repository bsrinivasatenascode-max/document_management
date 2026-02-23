from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
from app.models.document import DocumentStatus

class DocumentBase(BaseModel):
    filename: str
    status: DocumentStatus

class DocumentCreate(BaseModel):
    pass

class DocumentUpdateStatus(BaseModel):
    status: DocumentStatus

class DocumentOut(DocumentBase):
    id: int
    file_path: str
    uploaded_by: int
    created_at: datetime

    class Config:
        from_attributes = True

class DocumentStatusHistoryOut(BaseModel):
    id: int
    status: DocumentStatus
    changed_by: int
    timestamp: datetime

    class Config:
        from_attributes = True

class DocumentWithHistory(DocumentOut):
    history: List[DocumentStatusHistoryOut] = []

class DocumentFilterParams(BaseModel):
    status: Optional[DocumentStatus] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    filename: Optional[str] = None
    limit: int = 10
    offset: int = 0