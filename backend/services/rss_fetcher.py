"""
Startup Job Fetcher
===================
Fetches jobs from sources that provide direct application methods.

SOURCES:
1. Remotive - High quality remote jobs with direct company links
2. Jobicy - Remote jobs with company info
3. Hacker News Jobs - YC startups posting directly  
4. GitHub Jobs API - Tech jobs with company info
"""

import feedparser
import requests
import json
import re
from datetime import datetime
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# =============================================================================
# JOB SOURCES - Focused on direct applications
# =============================================================================

JOB_SOURCES = [
    {
        "name": "Remotive",
        "url": "https://remotive.com/api/remote-jobs",
        "type": "json",
        "data_key": "jobs",
        "description": "Quality remote jobs with direct company links",
    },
    {
        "name": "Jobicy",
        "url": "https://jobicy.com/api/v2/remote-jobs?count=50",
        "type": "json", 
        "data_key": "jobs",
        "description": "Global remote positions with salary info",
    },
    {
        "name": "HackerNews",
        "url": "https://hacker-news.firebaseio.com/v0/jobstories.json",
        "type": "hn",
        "data_key": None,
        "description": "YC startup jobs posted directly",
    },
]


def fetch_url(url: str, timeout: int = 30) -> Optional[str]:
    """Fetch URL with proper headers."""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'application/json, text/html, */*',
        }
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        return response.text
    except Exception as e:
        logger.error(f"Request failed for {url}: {e}")
        return None


def parse_date(date_string: Optional[str]) -> Optional[datetime]:
    """Parse various date formats."""
    if not date_string:
        return None
    
    # Handle Unix timestamp
    if isinstance(date_string, (int, float)):
        try:
            return datetime.fromtimestamp(date_string)
        except:
            return None
    
    formats = [
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
        "%a, %d %b %Y %H:%M:%S %z",
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_string, fmt)
        except ValueError:
            continue
    
    return None


def detect_role_type(title: str, tags: list = None, description: str = "") -> str:
    """Categorize job based on keywords."""
    text = (title + " " + description + " " + " ".join(tags or [])).lower()
    
    role_keywords = {
        "engineering": ["engineer", "developer", "programmer", "software", "backend", 
                       "frontend", "fullstack", "full-stack", "devops", "sre", "python", 
                       "javascript", "react", "node", "java", "golang", "rust", "ios", "android"],
        "design": ["designer", "ui", "ux", "graphic", "creative", "visual", "figma"],
        "product": ["product manager", "product owner", "pm", "product lead"],
        "marketing": ["marketing", "seo", "content", "growth", "social media"],
        "sales": ["sales", "account executive", "business development"],
        "data": ["data scientist", "data analyst", "data engineer", "machine learning", "ml", "ai"],
        "support": ["support", "customer success", "customer service"],
        "writing": ["writer", "copywriter", "editor", "technical writer"],
    }
    
    for role, keywords in role_keywords.items():
        if any(keyword in text for keyword in keywords):
            return role
    
    return "other"


def extract_email_from_text(text: str) -> Optional[str]:
    """Extract email address from text."""
    if not text:
        return None
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    matches = re.findall(email_pattern, text)
    if matches:
        return matches[0]
    return None


def extract_company_url(text: str, url: str = "") -> Optional[str]:
    """Try to extract company website from text or job URL."""
    # Try to get company domain from job URL
    if url:
        # If it's from a company's careers page
        domain_match = re.match(r'https?://(?:www\.)?([^/]+)', url)
        if domain_match:
            domain = domain_match.group(1)
            # Skip job board domains
            job_boards = ['remotive.com', 'jobicy.com', 'remoteok.com', 'linkedin.com', 
                         'indeed.com', 'greenhouse.io', 'lever.co', 'ycombinator.com']
            if not any(jb in domain for jb in job_boards):
                return f"https://{domain}"
    
    # Try to extract from text
    if text:
        url_pattern = r'https?://(?:www\.)?([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
        matches = re.findall(url_pattern, text)
        for match in matches:
            if not any(jb in match for jb in ['remotive', 'jobicy', 'greenhouse', 'lever']):
                return f"https://{match}"
    
    return None


# =============================================================================
# Source-specific parsers
# =============================================================================

def parse_remotive_job(job: dict) -> dict:
    """Parse Remotive API job."""
    description = job.get("description", "")
    company_url = job.get("company_url") or extract_company_url(description, job.get("url", ""))
    contact_email = extract_email_from_text(description)
    
    return {
        "title": job.get("title", "")[:500],
        "company": job.get("company_name", "Unknown Company")[:255],
        "location": job.get("candidate_required_location", "Remote")[:255],
        "url": job.get("url", ""),
        "source": "Remotive",
        "role_type": detect_role_type(job.get("title", ""), job.get("tags", []), description),
        "description": description[:5000],
        "logo_url": job.get("company_logo"),
        "posted_at": parse_date(job.get("publication_date")),
        "company_url": company_url,
        "contact_email": contact_email,
        "application_type": "direct" if company_url else "platform",
    }


def parse_jobicy_job(job: dict) -> dict:
    """Parse Jobicy API job."""
    description = job.get("jobExcerpt", "")
    company_url = job.get("companyWebsite")
    
    # Build salary string
    salary = None
    if job.get("annualSalaryMin") and job.get("annualSalaryMax"):
        salary = f"${job.get('annualSalaryMin'):,} - ${job.get('annualSalaryMax'):,}"
    
    return {
        "title": job.get("jobTitle", "")[:500],
        "company": job.get("companyName", "Unknown Company")[:255],
        "location": job.get("jobGeo", "Remote")[:255],
        "url": job.get("url", ""),
        "source": "Jobicy",
        "role_type": detect_role_type(job.get("jobTitle", ""), [], description),
        "description": description[:5000],
        "logo_url": job.get("companyLogo"),
        "posted_at": parse_date(job.get("pubDate")),
        "company_url": company_url,
        "contact_email": None,
        "application_type": "direct",
        "salary": salary,
    }


def fetch_hn_job_details(job_id: int) -> Optional[dict]:
    """Fetch individual HN job details."""
    url = f"https://hacker-news.firebaseio.com/v0/item/{job_id}.json"
    content = fetch_url(url, timeout=10)
    if content:
        try:
            return json.loads(content)
        except:
            pass
    return None


def parse_hn_job(job: dict) -> Optional[dict]:
    """Parse Hacker News job posting."""
    if not job or job.get("type") != "job":
        return None
    
    title = job.get("title", "")
    text = job.get("text", "")
    
    # HN job titles often have format: "Company Name (YC Batch) is hiring..."
    company = "Unknown Company"
    company_match = re.match(r'^([^(]+)\s*\(', title)
    if company_match:
        company = company_match.group(1).strip()
    else:
        # Try to extract from beginning of title
        parts = title.split(' is hiring')
        if len(parts) > 1:
            company = parts[0].strip()
        else:
            parts = title.split(' hiring')
            if len(parts) > 1:
                company = parts[0].strip()
    
    # Clean up title
    clean_title = title
    if " is hiring" in title.lower():
        clean_title = title.split(" is hiring", 1)[-1].strip()
        if not clean_title:
            clean_title = "Various Positions"
    
    # Extract email from job text
    contact_email = extract_email_from_text(text)
    
    # Extract company URL
    company_url = extract_company_url(text, job.get("url", ""))
    
    # Check for YC batch
    yc_batch = None
    yc_match = re.search(r'\(YC ([SW]\d{2})\)', title)
    if yc_match:
        yc_batch = yc_match.group(1)
    
    return {
        "title": clean_title[:500] if clean_title else title[:500],
        "company": company[:255],
        "location": "Remote",
        "url": job.get("url") or f"https://news.ycombinator.com/item?id={job.get('id')}",
        "source": "HackerNews",
        "role_type": detect_role_type(title, [], text),
        "description": text[:5000] if text else None,
        "logo_url": None,
        "posted_at": parse_date(job.get("time")),
        "company_url": company_url,
        "contact_email": contact_email,
        "application_type": "email" if contact_email else ("direct" if company_url else "hn_post"),
        "yc_batch": yc_batch,
    }


def fetch_hn_jobs() -> List[dict]:
    """Fetch jobs from Hacker News."""
    jobs = []
    
    logger.info("Fetching jobs from HackerNews...")
    
    # Get list of job IDs
    content = fetch_url("https://hacker-news.firebaseio.com/v0/jobstories.json")
    if not content:
        return jobs
    
    try:
        job_ids = json.loads(content)[:30]  # Limit to 30 jobs
    except:
        return jobs
    
    # Fetch each job
    for job_id in job_ids:
        job_data = fetch_hn_job_details(job_id)
        if job_data:
            parsed = parse_hn_job(job_data)
            if parsed and parsed.get("url"):
                jobs.append(parsed)
    
    logger.info(f"Found {len(jobs)} jobs from HackerNews")
    return jobs


def fetch_from_source(source_config: dict) -> List[dict]:
    """Fetch jobs from a single source."""
    jobs = []
    source_name = source_config["name"]
    
    logger.info(f"Fetching jobs from {source_name}...")
    
    # Special handling for Hacker News
    if source_config["type"] == "hn":
        return fetch_hn_jobs()
    
    try:
        content = fetch_url(source_config["url"])
        if not content:
            logger.warning(f"No content from {source_name}")
            return jobs
        
        data = json.loads(content)
        
        # Extract job list
        if source_config["data_key"]:
            entries = data.get(source_config["data_key"], [])
        else:
            entries = data if isinstance(data, list) else []
        
        # Parse based on source
        parsers = {
            "Remotive": parse_remotive_job,
            "Jobicy": parse_jobicy_job,
        }
        
        parser = parsers.get(source_name)
        if not parser:
            logger.warning(f"No parser for {source_name}")
            return jobs
        
        for entry in entries[:50]:
            try:
                job = parser(entry)
                if job and job.get("url"):
                    jobs.append(job)
            except Exception as e:
                logger.error(f"Error parsing job from {source_name}: {e}")
                continue
        
        logger.info(f"Found {len(jobs)} jobs from {source_name}")
        
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error for {source_name}: {e}")
    except Exception as e:
        logger.error(f"Error fetching from {source_name}: {e}")
    
    return jobs


def save_jobs_to_db(db: Session, jobs: List[Dict]) -> int:
    """Save jobs to database."""
    from models import Job
    
    new_count = 0
    
    for job_data in jobs:
        existing = db.query(Job).filter(Job.url == job_data["url"]).first()
        if existing:
            continue
        
        # Only remove fields that aren't in the model
        extra_fields = ["yc_batch"]  # Keep company_url, contact_email, etc.
        job_data_clean = {k: v for k, v in job_data.items() if k not in extra_fields}
        
        job = Job(**job_data_clean)
        db.add(job)
        
        try:
            db.commit()
            new_count += 1
        except IntegrityError:
            db.rollback()
            continue
    
    return new_count



def fetch_all_rss_jobs(db: Session) -> Dict:
    """Fetch jobs from all sources."""
    logger.info("=" * 50)
    logger.info("Starting job fetch from startup-friendly sources...")
    logger.info("=" * 50)
    
    all_jobs = []
    
    for source in JOB_SOURCES:
        jobs = fetch_from_source(source)
        all_jobs.extend(jobs)
    
    new_count = save_jobs_to_db(db, all_jobs)
    
    logger.info(f"Fetch complete: {new_count} new jobs added out of {len(all_jobs)} fetched")
    
    return {
        "total_fetched": len(all_jobs),
        "new_jobs_count": new_count,
    }
