"""
Database Configuration
======================
This file sets up the connection to our SQLite database.

WHY SQLITE?
- Zero configuration - it's just a file
- No separate database server needed
- Perfect for small to medium projects
- Ships with Python

HOW IT WORKS:
1. SQLAlchemy connects to "jobs.db" file
2. We create a "session" to talk to the database
3. Models (tables) are created automatically
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Database URL - SQLite stores everything in this file
# The file will be created in the backend folder
DATABASE_URL = "sqlite:///./jobs.db"

# Create the database engine
# check_same_thread=False is needed for SQLite with FastAPI
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False}
)

# SessionLocal is a factory for database sessions
# Each request gets its own session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for our database models
# All our tables will inherit from this
Base = declarative_base()


def get_db():
    """
    Dependency that provides a database session.
    
    Used in FastAPI endpoints like this:
        def get_jobs(db: Session = Depends(get_db)):
            ...
    
    The 'finally' ensures the session is closed even if there's an error.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
