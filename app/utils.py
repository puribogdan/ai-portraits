from fastapi import BackgroundTasks
from uuid import uuid4
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Job, Asset, Result
from app.pipeline.workflow import run_pipeline
from app.emailer import send_portrait_email
from app.storage import delete_file
import asyncio
from typing import List, Dict

def generate_job_id() -> str:
    return str(uuid4())

def log_message(message: str):
    print(f"[{datetime.now()}] {message}")

async def process_job(job_id: str, db: Session):
    job = db.query(Job).filter(Job.job_id == job_id).first()
    assets = db.query(Asset).filter(Asset.job_id == job_id).all()
    input_assets = [{'type': a.type, 'path': a.path} for a in assets]
    styles = ['business', 'modern founder']  # Mock styles
    job.status = "processing"
    db.commit()
    results = run_pipeline(input_assets, styles, job_id)
    # Real pipeline neutral Asset
    neutral_asset = Asset(job_id=job_id, type="neutral", path=results[0]['image_path'] if 'neutral' in results else results[0]['image_path'])
    db.add(neutral_asset)
    for res in results:
        result = Result(job_id=job_id, style=res['style'], image_path=res['image_path'], similarity_score=res['score'])
        db.add(result)
    db.commit()
    job.status = "completed"
    db.commit()
    send_portrait_email(job_id, job.email, results)
    # Schedule cleanup
    asyncio.create_task(cleanup_job(job_id, db))

async def cleanup_job(job_id: str, db: Session):
    # Stub: await asyncio.sleep(604800)  # 7 days
    await asyncio.sleep(604800)
    job = db.query(Job).filter(Job.job_id == job_id).first()
    if datetime.utcnow() - job.created_at > timedelta(days=7):
        for asset in db.query(Asset).filter(Asset.job_id == job_id).all():
            delete_file(asset.path)
            db.delete(asset)
        for result in db.query(Result).filter(Result.job_id == job_id).all():
            delete_file(result.image_path)
            db.delete(result)
        db.delete(job)
        db.commit()