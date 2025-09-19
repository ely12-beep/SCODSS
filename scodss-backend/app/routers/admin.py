from typing import Optional
from fastapi import APIRouter, Depends, Header, HTTPException, status

from ..core.storage import store

router = APIRouter()

ADMIN_TOKEN = "dev-admin-token"


def require_admin(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing token")
    token = authorization.split(" ", 1)[1]
    if token != ADMIN_TOKEN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid token")
    return True

@router.post("/login")
async def login(username: str, password: str):
    return {"token": ADMIN_TOKEN}

@router.patch("/submissions/{submission_id}")
async def update_submission(submission_id: int, payload: dict, _: bool = Depends(require_admin)):
    updated = store.update(submission_id, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="Submission not found")
    return updated
