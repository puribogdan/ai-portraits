from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column, String, ForeignKey
from typing import Optional, List
from datetime import datetime

class Job(SQLModel, table=True):
    __tablename__ = "jobs"
    id: Optional[int] = Field(default=None, primary_key=True)
    job_id: str = Field(sa_column=Column(String, unique=True, index=True))
    status: str = "pending"
    email: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    assets: List["Asset"] = Relationship(back_populates="job", sa_relationship_kwargs={"cascade": "all, delete-orphan"})
    results: List["Result"] = Relationship(back_populates="job")

class Asset(SQLModel, table=True):
    __tablename__ = "assets"
    id: Optional[int] = Field(default=None, primary_key=True)
    job_id: str = Field(sa_column=Column(String, ForeignKey("jobs.job_id")))
    type: str  # e.g., "front", "neutral"
    path: str
    embedding: Optional[bytes] = None
    job: Optional["Job"] = Relationship(back_populates="assets")
class Result(SQLModel, table=True):
    __tablename__ = "results"
    id: Optional[int] = Field(default=None, primary_key=True)
    job_id: str = Field(sa_column=Column(String, ForeignKey("jobs.job_id")))
    style: str
    image_path: str
    similarity_score: float
    job: Optional["Job"] = Relationship(back_populates="results")