from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any, Optional
import os


app = FastAPI(title="SCODSS Backend", version="0.1.0")

# Allow same-origin and local testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static site (mirrored frontend)
FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PUBLIC_DIR = os.path.abspath(os.path.join(FRONTEND_DIR))

# If running from repo root, also try /workspace/scodss
if not os.path.isdir(PUBLIC_DIR):
    PUBLIC_DIR = "/workspace/scodss"

static_mount_dir = PUBLIC_DIR

app.mount("/", StaticFiles(directory=static_mount_dir, html=True), name="static")


# In-memory storage stub to be replaced by file-backed layer later
submissions: Dict[str, Dict[str, Any]] = {}


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/api/submit")
async def submit_documents(
    fullname: str = Form(...),
    age: int = Form(...),
    contact: str = Form(...),
    sex: str = Form(...),
    address: str = Form(...),
    gname: Optional[str] = Form(None),
    gcontact: Optional[str] = Form(None),
    scid: UploadFile = File(...),
    govid: UploadFile = File(...),
    barangay: Optional[UploadFile] = File(None),
    medical: Optional[UploadFile] = File(None),
    birth: Optional[UploadFile] = File(None),
):
    # Generate a simple unique id
    unique_id = f"SCD-{len(submissions) + 1:05d}"

    saved_files = {}
    uploads_root = "/workspace/scodss/uploads"
    os.makedirs(uploads_root, exist_ok=True)

    async def save_upload(name: str, file: Optional[UploadFile]):
        if file is None:
            return None
        dest = os.path.join(uploads_root, f"{unique_id}-{name}-{file.filename}")
        with open(dest, "wb") as out:
            content = await file.read()
            out.write(content)
        return dest

    saved_files["scid"] = await save_upload("scid", scid)
    saved_files["govid"] = await save_upload("govid", govid)
    saved_files["barangay"] = await save_upload("barangay", barangay)
    saved_files["medical"] = await save_upload("medical", medical)
    saved_files["birth"] = await save_upload("birth", birth)

    submissions[unique_id] = {
        "info": {
            "fullname": fullname,
            "age": age,
            "contact": contact,
            "sex": sex,
            "address": address,
            "gname": gname,
            "gcontact": gcontact,
        },
        "files": saved_files,
        "status": "Pending Review",
        "notes": "",
    }

    return {"message": "Submitted", "id": unique_id}


@app.get("/api/status/{submission_id}")
def get_status(submission_id: str):
    data = submissions.get(submission_id)
    if not data:
        raise HTTPException(status_code=404, detail="Not found")
    return {"id": submission_id, "status": data["status"], "info": data["info"]}


@app.get("/api/admin/submissions")
def list_submissions():
    return [
        {"id": sid, "status": s["status"], "info": s["info"], "files": list(s["files"].keys())}
        for sid, s in submissions.items()
    ]


@app.post("/api/admin/submissions/{submission_id}/status")
def update_status(submission_id: str, status: str = Form(...), notes: Optional[str] = Form(None)):
    if submission_id not in submissions:
        raise HTTPException(status_code=404, detail="Not found")
    submissions[submission_id]["status"] = status
    submissions[submission_id]["notes"] = notes or ""
    return {"ok": True}

