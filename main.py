import os
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from schemas import UrlCreate, UrlResponse, UrlAnalytics
from database import engine, Base, get_db
from models import URL, Users
from utils import generateSecretCode
from dotenv import load_dotenv
from pathlib import Path
from fastapi.responses import RedirectResponse
from datetime import datetime
from config import INDIAN_TIMEZONE
from auth import router as auth_router
from security import get_current_user

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR /'.env')

app = FastAPI()
app.include_router(auth_router)

Base.metadata.create_all(bind=engine)

@app.get("/")
def home():
    return {"message": "Welcome to URL shortener FASTAPI!"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "application": "URL shortener FASTAPI"}

@app.post("/api/shorten", response_model=UrlResponse)
def create_short_url(url_create: UrlCreate,db: Session = Depends(get_db), loggedInUser: Users = Depends(get_current_user)):
    for attempt in range(5):
        shortCode = generateSecretCode()
        existingUrl = db.query(URL).filter(URL.short_code == shortCode).first()
        
        if existingUrl:
            continue
        
        # print("expires_at value:", url_create.expires_at)
        
        new_url = URL(
            original_url = str(url_create.original_url),
            short_code = shortCode,
            clicks=0,
            expires_at = url_create.expires_at,
            user_id = loggedInUser.id
        )
        
        if url_create.expires_at:
                expiry_display = url_create.expires_at.strftime("%d-%m-%Y %I:%M %p")
        
        try:
            # print("before insert:", new_url.expires_at)
            db.add(new_url)
            db.commit()
            db.refresh(new_url)
            # print("After insert:", new_url.expires_at)
            break
        
        except IntegrityError:
            db.rollback()
            
    else:
        raise HTTPException(
            status_code=500,
            detail="Unable to generate a unique short code."
        )
    
    return {
       "original_url": new_url.original_url,
        "short_code": new_url.short_code,
        "short_url": f"{os.getenv('BASE_URL')}/{new_url.short_code}",
        "clicks": new_url.clicks,
        "expires_at": new_url.expires_at if new_url.expires_at else None
    }

@app.get("/db-check")
def db_check():
    try:
        with engine.connect() as connection:
            return {"status": "Database connection is healthy."}
    except Exception as e:
        return {"error": "Database connection failed.", "error": str(e)}
    
# @app.get("/db-session-check")
# def db_session_check(db: Session = Depends(get_db)):
#     return {"status":"Database session is healthy."}

@app.get("/{shortCode}")
def redirect_url(shortCode: str, db:Session = Depends(get_db)):
    url_record = db.query(URL).filter(URL.short_code == shortCode).first()
    
    if not url_record:
        raise HTTPException(
            status_code=404,
            detail="Short Code not found"
        )
        
    # print("url_record.expires_at:", url_record.expires_at)
    current_time = datetime.now().replace(tzinfo=None)
    print("Current UTC time:", current_time)
        
    if (url_record.expires_at and url_record.expires_at < current_time):
        raise HTTPException(
            status_code=410,
            detail="This short URL has expired"
        )
    
    # normal click count increment
    # url_record.clicks += 1
    
    # atomic click count increment
    db.query(URL).filter(URL.id == url_record.id).update(
        {
            URL.clicks : URL.clicks + 1
        },
        synchronize_session=False
    )
        
    db.commit()
    
    return RedirectResponse(
        url = url_record.original_url,
        status_code=302
    ) 
        
@app.get("/api/analytics/{shortCode}", response_model=UrlAnalytics)
def get_url_analytics(shortCode:str, db:Session = Depends(get_db), loggedInUser: Users = Depends(get_current_user)):
    
    # get url of given short code of logged in user 
    url_record = db.query(URL).filter(URL.short_code == shortCode, URL.user_id == loggedInUser.id).first()
    
    if not url_record:
        raise HTTPException(
            status_code=404,
            detail="Short URL not found"
        )
        
    return {
        "short_code": url_record.short_code,
        "original_url": url_record.original_url,
        "clicks": url_record.clicks
    }