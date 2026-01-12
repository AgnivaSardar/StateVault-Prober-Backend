from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from playwright.sync_api import sync_playwright
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
import os

# Database setup (optional - gracefully handle if DB is unavailable)
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://statevault:statevault_secret@localhost:5432/statevault_db")
DB_ENABLED = False
SessionLocal = None

try:
    engine = create_engine(DATABASE_URL, connect_args={"connect_timeout": 3})
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base = declarative_base()
    
    # Models
    class Endpoint(Base):
        __tablename__ = "endpoints"
        
        id = Column(Integer, primary_key=True, index=True)
        url = Column(String, index=True)
        method = Column(String)
        target_domain = Column(String)
        discovered_at = Column(DateTime, default=datetime.utcnow)
        request_headers = Column(Text, nullable=True)
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    DB_ENABLED = True
    print("[OK] Database connected")
except Exception as e:
    print(f"[WARNING] Database unavailable (running without persistence): {e}")
    Base = None
    Endpoint = None

# Thread pool for blocking Playwright operations
executor = ThreadPoolExecutor(max_workers=3)

def run_crawler_sync(target_url: str):
    """Run Playwright crawler synchronously in thread pool"""
    endpoints = []
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            # Capture all requests
            def handle_request(req):
                endpoints.append({
                    "url": req.url,
                    "method": req.method,
                    "headers": str(req.headers)
                })
            
            page.on("request", handle_request)
            
            try:
                page.goto(target_url, wait_until="networkidle", timeout=30000)
                page.wait_for_timeout(5000)  # Explore 5s
            except Exception as e:
                browser.close()
                return {
                    "error": f"Navigation error: {type(e).__name__}: {str(e)}", 
                    "endpoints": endpoints[:10], 
                    "total_discovered": len(endpoints)
                }
            
            browser.close()
    except Exception as e:
        import traceback
        return {
            "error": f"Playwright error: {type(e).__name__}: {str(e)}", 
            "endpoints": [],
            "total_discovered": 0
        }
    
    return {
        "endpoints": endpoints[:10],
        "total_discovered": len(endpoints),
        "all_endpoints": endpoints[:50]  # For DB save
    }

# FastAPI app
app = FastAPI()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class ScanRequest(BaseModel):
    target: str

@app.get("/")
async def root():
    return {"status": "Backend ready"}

@app.post("/scan")
async def scan(request: ScanRequest):
    """Crawl target site and capture all HTTP endpoints"""
    import asyncio
    
    # Run sync Playwright in thread pool to avoid Windows event loop issues
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(executor, run_crawler_sync, request.target)
    
    # Check for errors
    if "error" in result:
        result["db_enabled"] = DB_ENABLED
        return result
    
    # Save to database if enabled
    if DB_ENABLED and SessionLocal and "all_endpoints" in result:
        db = SessionLocal()
        try:
            for ep in result["all_endpoints"]:
                endpoint_obj = Endpoint(
                    url=ep["url"],
                    method=ep["method"],
                    target_domain=request.target,
                    request_headers=ep["headers"]
                )
                db.add(endpoint_obj)
            db.commit()
        except Exception as e:
            db.rollback()
            print(f"DB error: {e}")
        finally:
            db.close()
    
    # Remove all_endpoints from response (only for DB save)
    result.pop("all_endpoints", None)
    result["db_enabled"] = DB_ENABLED
    
    return result

@app.get("/endpoints")
async def get_endpoints():
    """Retrieve all discovered endpoints from database"""
    if not DB_ENABLED or not SessionLocal:
        return {"error": "Database not available", "endpoints": []}
    
    db = SessionLocal()
    try:
        endpoints = db.query(Endpoint).order_by(Endpoint.discovered_at.desc()).limit(100).all()
        return {
            "endpoints": [
                {
                    "id": ep.id,
                    "url": ep.url,
                    "method": ep.method,
                    "target_domain": ep.target_domain,
                    "discovered_at": ep.discovered_at.isoformat()
                }
                for ep in endpoints
            ]
        }
    finally:
        db.close()
