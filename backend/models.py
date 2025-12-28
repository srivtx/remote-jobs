"""
Database Models
===============
Models define the structure of our database tables.

Think of a model as a blueprint for a table:
- Each class = one table
- Each attribute = one column
- Each instance = one row

Our Job model stores all the information about a job posting.
"""

from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from database import Base


class Job(Base):
    """
    Job table - stores all job postings.
    
    Example row:
        id: 1
        title: "Senior Python Developer"
        company: "Acme Corp"
        location: "Remote - US"
        url: "https://example.com/apply"
        source: "HackerNews"
        role_type: "engineering"
        company_url: "https://acme.com"
        contact_email: "jobs@acme.com"
        application_type: "email"
    """
    
    # Table name in the database
    __tablename__ = "jobs"
    
    # Primary key - unique identifier for each job
    id = Column(Integer, primary_key=True, index=True)
    
    # Job details
    title = Column(String(500), nullable=False)
    company = Column(String(255), nullable=False)
    location = Column(String(255), default="Remote")
    
    # Link to apply
    url = Column(String(1000), nullable=False, unique=True)
    
    # Where we found this job
    source = Column(String(100), nullable=False)
    
    # Job category for filtering
    role_type = Column(String(100), default="other")
    
    # Full job description
    description = Column(Text, nullable=True)
    
    # Company logo URL
    logo_url = Column(String(1000), nullable=True)
    
    # === NEW FIELDS FOR DIRECT APPLICATIONS ===
    
    # Company website (for researching before applying)
    company_url = Column(String(1000), nullable=True)
    
    # HR/Contact email if available
    contact_email = Column(String(255), nullable=True)
    
    # How to apply: "email", "direct", "platform", "hn_post"
    application_type = Column(String(50), default="platform")
    
    # Salary info if available
    salary = Column(String(100), nullable=True)
    
    # When the job was originally posted
    posted_at = Column(DateTime(timezone=True), nullable=True)
    
    # When we fetched this job
    fetched_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<Job {self.title} at {self.company}>"

