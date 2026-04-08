import os
import uuid
import aiofiles
from datetime import datetime
from app.config import settings
from fastapi import UploadFile, HTTPException

class FileHandler:
    @staticmethod
    def validate_file(file: UploadFile):
        # Check file extension
        ext = file.filename.split('.')[-1].lower()
        if ext not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400, 
                detail=f"File type not allowed. Supported types: {', '.join(settings.ALLOWED_EXTENSIONS)}"
            )
        
        # We'll check the size in the upload route or by reading the file stream
        return ext

    @staticmethod
    async def save_file(file: UploadFile):
        ext = FileHandler.validate_file(file)
        unique_id = str(uuid.uuid4())
        filename = f"{unique_id}.{ext}"
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
        
        # Save file to disk
        async with aiofiles.open(file_path, "wb") as out_file:
            content = await file.read()
            
            # Check file size
            if len(content) > settings.max_file_size_bytes:
                raise HTTPException(
                    status_code=400,
                    detail=f"File size exceeds limit of {settings.MAX_FILE_SIZE_MB}MB"
                )
            
            await out_file.write(content)
            
        metadata = {
            "file_id": unique_id,
            "original_name": file.filename,
            "type": ext,
            "size": len(content),
            "upload_time": datetime.now().isoformat(),
            "file_path": file_path
        }
        
        return metadata

    @staticmethod
    def get_file_path(file_id: str):
        for filename in os.listdir(settings.UPLOAD_DIR):
            if filename.startswith(file_id):
                return os.path.join(settings.UPLOAD_DIR, filename)
        return None
