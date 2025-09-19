from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, File, HTTPException, UploadFile, status, Form
from fastapi.responses import FileResponse

from ..core.storage import store

UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

router = APIRouter()

@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_submission(
    full_name: str = Form(...),
    contact_number: str = Form(...),
    address: str = Form(...),
    document_type: str = Form(...),
    notes: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
):
    file_name = None
    file_path = None
    if file is not None:
        timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
        safe_name = f"{timestamp}_{Path(file.filename).name}"
        path = UPLOAD_DIR / safe_name
        content = await file.read()
        path.write_bytes(content)
        file_name = file.filename
        file_path = str(path)

    record = store.create(
        {
            "full_name": full_name,
            "contact_number": contact_number,
            "address": address,
            "document_type": document_type,
            "notes": notes,
            "file_name": file_name,
            "file_path": file_path,
        }
    )
    return record

@router.get("/")
async def list_submissions():
    return store.list()

@router.get("/{submission_id}")
async def get_submission(submission_id: int):
    record = store.get(submission_id)
    if not record:
        raise HTTPException(status_code=404, detail="Submission not found")
    return record

@router.get("/{submission_id}/file")
async def download_file(submission_id: int):
    record = store.get(submission_id)
    if not record or not record.get("file_path"):
        raise HTTPException(status_code=404, detail="File not found")
    path = Path(record["file_path"])
    if not path.exists():
        raise HTTPException(status_code=404, detail="File missing on server")
    return FileResponse(path, filename=record.get("file_name") or path.name)

