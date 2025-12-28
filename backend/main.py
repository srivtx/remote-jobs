"""
Remote Job Aggregator - Main API
================================

This is the entry point of our FastAPI backend.

WHAT THIS FILE DOES:
1. Creates the FastAPI app
2. Sets up the database tables
3. Defines API endpoints (routes)
4. Starts the scheduler when the app runs
5. Configures CORS (so our React frontend can talk to this)

HOW TO RUN:
    cd backend
    uvicorn main:app --reload

Then visit http://localhost:8000/docs for interactive API documentation!
"""

from fastapi import FastAPI, Depends, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
from contextlib import asynccontextmanager
import logging

# Import our modules
from database import engine, get_db, Base
from models import Job
from schemas import JobResponse, JobSearchParams, FetchResult
from scheduler import start_scheduler, stop_scheduler
from services.rss_fetcher import fetch_all_rss_jobs

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# =============================================================================
# APPLICATION LIFECYCLE
# =============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager handles startup and shutdown events.
    
    On startup:
    - Create database tables
    - Start the job scheduler
    
    On shutdown:
    - Stop the scheduler gracefully
    """
    # === STARTUP ===
    logger.info("🚀 Starting Remote Job Aggregator...")
    
    # Create all database tables (if they don't exist)
    Base.metadata.create_all(bind=engine)
    logger.info("✅ Database tables created")
    
    # Start the background scheduler
    start_scheduler()
    
    yield  # App is running
    
    # === SHUTDOWN ===
    logger.info("Shutting down...")
    stop_scheduler()


# =============================================================================
# CREATE THE APP
# =============================================================================

app = FastAPI(
    title="Remote Job Aggregator",
    description="""
    A simple API to collect and browse remote job postings.
    
    ## Features
    - 📡 Fetches jobs from multiple RSS feeds
    - 🔍 Search and filter jobs
    - ⏰ Automatic updates twice daily
    """,
    version="1.0.0",
    lifespan=lifespan,
)


# =============================================================================
# CORS CONFIGURATION
# =============================================================================
# CORS (Cross-Origin Resource Sharing) allows our React frontend
# to make requests to this backend. Without this, browsers block
# requests from localhost:5173 (React) to localhost:8000 (FastAPI).

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite dev server
        "http://localhost:3000",  # Alternative port
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)


# =============================================================================
# API ENDPOINTS
# =============================================================================

@app.get("/")
def root():
    """
    Health check endpoint.
    Visit http://localhost:8000/ to see if the API is running.
    """
    return {
        "status": "running",
        "message": "Remote Job Aggregator API",
        "docs": "Visit /docs for interactive documentation",
    }


@app.get("/jobs", response_model=List[JobResponse])
def get_jobs(
    keyword: Optional[str] = Query(None, description="Search in title, company, description"),
    role_type: Optional[str] = Query(None, description="Filter by role type"),
    source: Optional[str] = Query(None, description="Filter by source"),
    limit: int = Query(50, ge=1, le=200, description="Max results to return"),
    offset: int = Query(0, ge=0, description="Skip this many results (for pagination)"),
    db: Session = Depends(get_db),
):
    """
    Get all jobs with optional filtering.
    
    **Examples:**
    - `/jobs` - Get all jobs
    - `/jobs?keyword=python` - Search for Python jobs
    - `/jobs?role_type=engineering` - Only engineering jobs
    - `/jobs?source=RemoteOK` - Only jobs from RemoteOK
    - `/jobs?keyword=react&role_type=engineering` - Combine filters
    """
    # Start with all jobs, newest first
    query = db.query(Job).order_by(Job.posted_at.desc().nullslast())
    
    # Apply keyword search
    if keyword:
        search_term = f"%{keyword}%"
        query = query.filter(
            or_(
                Job.title.ilike(search_term),
                Job.company.ilike(search_term),
                Job.description.ilike(search_term),
            )
        )
    
    # Filter by role type
    if role_type:
        query = query.filter(Job.role_type == role_type.lower())
    
    # Filter by source
    if source:
        query = query.filter(Job.source == source)
    
    # Apply pagination
    jobs = query.offset(offset).limit(limit).all()
    
    return jobs


@app.get("/jobs/{job_id}", response_model=JobResponse)
def get_job(job_id: int, db: Session = Depends(get_db)):
    """
    Get a single job by its ID.
    
    Useful for viewing job details on a dedicated page.
    """
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return job


@app.get("/sources")
def get_sources(db: Session = Depends(get_db)):
    """
    Get a list of all job sources.
    
    Useful for populating a dropdown filter in the UI.
    """
    sources = db.query(Job.source).distinct().all()
    return [source[0] for source in sources]


@app.get("/role-types")
def get_role_types(db: Session = Depends(get_db)):
    """
    Get a list of all role types.
    
    Useful for populating a filter dropdown in the UI.
    """
    role_types = db.query(Job.role_type).distinct().all()
    return [role[0] for role in role_types]


@app.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    """
    Get statistics about the jobs in the database.
    
    Returns counts by source and role type.
    """
    from sqlalchemy import func
    
    total_jobs = db.query(func.count(Job.id)).scalar()
    
    # Count by source
    by_source = (
        db.query(Job.source, func.count(Job.id))
        .group_by(Job.source)
        .all()
    )
    
    # Count by role type
    by_role = (
        db.query(Job.role_type, func.count(Job.id))
        .group_by(Job.role_type)
        .all()
    )
    
    return {
        "total_jobs": total_jobs,
        "by_source": {source: count for source, count in by_source},
        "by_role_type": {role: count for role, count in by_role},
    }


@app.post("/jobs/fetch", response_model=FetchResult)
def trigger_fetch(db: Session = Depends(get_db)):
    """
    Manually trigger a job fetch.
    
    This runs the same process as the scheduled fetch.
    Useful for:
    - Initial population of the database
    - Getting fresh jobs immediately
    - Testing the fetch process
    """
    logger.info("Manual fetch triggered via API")
    
    result = fetch_all_rss_jobs(db)
    
    return FetchResult(
        message="Fetch completed successfully",
        new_jobs_count=result["new_jobs_count"],
        total_fetched=result["total_fetched"],
    )


# =============================================================================
# RUN INSTRUCTIONS
# =============================================================================
# 
# To run this app:
#   1. cd backend
#   2. pip install -r requirements.txt
#   3. uvicorn main:app --reload
#
# Then:
#   - API docs: http://localhost:8000/docs
#   - Health check: http://localhost:8000/
#   - Get jobs: http://localhost:8000/jobs
#   - Trigger fetch: POST http://localhost:8000/jobs/fetch
