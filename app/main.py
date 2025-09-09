from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.models import Job, Asset, Result
from app.schemas import UploadRequest, GenerateRequest, StatusResponse
from sqlalchemy.orm import Session
from app.database import get_db, create_db_and_tables
from app.storage import upload_file
from app.utils import generate_job_id, process_job

from app.pipeline.workflow import run_pipeline
from app.emailer import send_portrait_email
app = FastAPI(title="AI Portraits API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="uploads", html=False), name="uploads")

@app.post("/upload")
async def upload(front_image: UploadFile = File(...), side_image: UploadFile = File(...), back_image: UploadFile = File(...), styles: list[str] = Form(...), email: str = Form(...), db: Session = Depends(get_db)):
    job_id = generate_job_id()
    job = Job(job_id=job_id, status="uploaded", email=email)
    db.add(job)
    db.commit()
    db.refresh(job)
    for file_obj, asset_type in [(front_image, 'front'), (side_image, 'side'), (back_image, 'back')]:
        content = await file_obj.read()
        path = upload_file(content, job_id, asset_type)
        asset = Asset(job_id=job_id, type=asset_type, path=path)
        db.add(asset)
        db.commit()
    return {"job_id": job_id, "status": "uploaded"}

@app.post("/generate")
async def generate(request: GenerateRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    job_id = request.job_id
    job = db.query(Job).filter(Job.job_id == job_id).first()
    if not job:
        raise HTTPException(404)
    job.status = "processing"
    db.commit()
    background_tasks.add_task(process_job, job_id, db)
    return {"message": "Generation started in background"}

@app.get("/status/{job_id}")
def status(job_id: str, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.job_id == job_id).first()
    if not job:
        raise HTTPException(404)
    results = db.query(Result).filter(Result.job_id == job_id).all()
    return {"status": job.status, "progress": "100%", "results": [{"style": r.style, "path": r.image_path, "score": r.similarity_score} for r in results]}

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app)