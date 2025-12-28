"""
Pydantic Schemas
================
Schemas define the shape of data going IN and OUT of our API.

WHY DO WE NEED BOTH MODELS AND SCHEMAS?
- Models = how data is stored in the database
- Schemas = how data is sent/received via API

Benefits:
1. Validation: Pydantic checks that incoming data is correct
2. Documentation: FastAPI uses schemas to generate API docs
3. Separation: We can hide internal fields from API responses
"""

from pydantic import BaseModel, HttpUrl
from datetime import datetime
from typing import Optional


class JobBase(BaseModel):
    """
    Base schema with fields common to all Job operations.
    """
    title: str
    company: str
    location: str = "Remote"
    url: str
    source: str
    role_type: str = "other"
    description: Optional[str] = None
    logo_url: Optional[str] = None
    posted_at: Optional[datetime] = None
    # New fields for direct applications
    company_url: Optional[str] = None
    contact_email: Optional[str] = None
    application_type: Optional[str] = "platform"
    salary: Optional[str] = None


class JobCreate(JobBase):
    """Schema for creating a new job."""
    pass


class JobResponse(JobBase):
    """
    Schema for API responses.
    
    Example JSON response:
    {
        "id": 1,
        "title": "Python Developer",
        "company": "YC Startup",
        "company_url": "https://startup.com",
        "contact_email": "jobs@startup.com",
        "application_type": "email",
        ...
    }
    """
    id: int
    fetched_at: datetime
    
    class Config:
        from_attributes = True



class JobSearchParams(BaseModel):
    """
    Schema for search/filter parameters.
    All fields are optional - user can filter by any combination.
    """
    keyword: Optional[str] = None      # Search in title, company, description
    role_type: Optional[str] = None    # Filter by role (engineering, design, etc.)
    source: Optional[str] = None       # Filter by source (RemoteOK, etc.)
    limit: int = 50                    # Max number of results
    offset: int = 0                    # For pagination


class FetchResult(BaseModel):
    """
    Response from the fetch endpoint.
    Reports how many new jobs were found and added.
    """
    message: str
    new_jobs_count: int
    total_fetched: int
