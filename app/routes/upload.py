from fastapi import APIRouter, UploadFile, File, HTTPException
from app.utils.file_handler import FileHandler
from typing import Dict, Any

router = APIRouter(prefix="/api/upload", tags=["Upload"])

# In-memory file metadata store for now
file_metadata_store: Dict[str, Any] = {}

@router.post("")
async def upload_file(file: UploadFile = File(...)):
    try:
        metadata = await FileHandler.save_file(file)
        file_id = metadata["file_id"]
        file_metadata_store[file_id] = metadata
        
        # We'll return the metadata but without the local file path for security
        response_metadata = metadata.copy()
        del response_metadata["file_path"]
        
        return {
            "status": "success",
            "message": "File uploaded successfully",
            "metadata": response_metadata
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{file_id}")
async def get_file_metadata(file_id: str):
    if file_id not in file_metadata_store:
        raise HTTPException(status_code=404, detail="File metadata not found")
    
    metadata = file_metadata_store[file_id].copy()
    del metadata["file_path"]
    return metadata
