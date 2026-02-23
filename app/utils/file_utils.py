import os
import aiofiles
from fastapi import HTTPException, status, UploadFile
from pathlib import Path
from app.core.config import settings

async def save_upload_file(file: UploadFile, upload_dir: str, user_id: int) -> str:
    user_dir = Path(upload_dir) / str(user_id)
    user_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = user_dir / file.filename
    counter = 1
    while file_path.exists():
        stem = file_path.stem
        suffix = file_path.suffix
        new_filename = f"{stem}_{counter}{suffix}"
        file_path = user_dir / new_filename
        counter += 1
    
    async with aiofiles.open(file_path, 'wb') as buffer:
        content = await file.read()
        await buffer.write(content)
    
    return str(file_path)

def validate_file(filename: str, file_size: int):
    ext = os.path.splitext(filename)[1].lower()
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed: {settings.ALLOWED_EXTENSIONS}"
        )
    if file_size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Max size: {settings.MAX_UPLOAD_SIZE} bytes"
        )