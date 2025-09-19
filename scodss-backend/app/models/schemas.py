from pydantic import BaseModel, Field
from typing import Optional, Literal, List
from datetime import datetime

class SubmissionCreate(BaseModel):
    full_name: str
    contact_number: str
    address: str
    document_type: str
    notes: Optional[str] = None

class Submission(BaseModel):
    id: int
    created_at: datetime
    status: Literal[pending, reviewing, approved, rejected]
    full_name: str
    contact_number: str
    address: str
    document_type: str
    notes: Optional[str] = None
    file_name: Optional[str] = None
    file_path: Optional[str] = None

class SubmissionUpdate(BaseModel):
    status: Optional[Literal[pending, reviewing, approved, rejected]] = None
    notes: Optional[str] = None

class AdminLoginRequest(BaseModel):
    username: str
    password: str

class AdminLoginResponse(BaseModel):
    token: str
