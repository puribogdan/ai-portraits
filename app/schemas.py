from pydantic import BaseModel
from typing import List, Optional

class UploadRequest(BaseModel):
    files: List[str]
    styles: List[str]
    email: str

class GenerateRequest(BaseModel):
    job_id: str

class StatusResponse(BaseModel):
    status: str
    progress: str
    results: Optional[List[dict]] = None