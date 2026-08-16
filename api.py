import os
import json
import threading
import time
from datetime import datetime, timedelta
import jwt
from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import subprocess

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

LOG_FILE = os.path.abspath("application_history.json")
AUTOMATION_PROCESS = None
LIVE_LOGS = ["[SYSTEM] Ready to connect."]

import config
from database import get_db_session, DBUser, DBHistory, DBSchedule

# JWT Auth Configuration
JWT_SECRET = "hireme_jwt_secret_key_2026_vtemp"
JWT_ALGORITHM = "HS256"
VALID_EMAIL = "vtemp4957@gmail.com"
VALID_PASSWORD = "vivek2175"

class LoginRequest(BaseModel):
    email: str
    password: str

class SignupRequest(BaseModel):
    name: str = ""
    email: str
    password: str

@app.post("/api/signup")
def signup(req: SignupRequest):
    email_clean = req.email.strip().lower()
    if not email_clean or not req.password:
        raise HTTPException(status_code=400, detail="Email and password are required.")

    db = get_db_session()
    try:
        existing = db.query(DBUser).filter(DBUser.email == email_clean).first()
        if existing:
            raise HTTPException(status_code=400, detail="An account with this email already exists.")

        name_str = req.name.strip() if req.name.strip() else email_clean.split('@')[0].capitalize()
        new_user = DBUser(email=email_clean, name=name_str, password=req.password)
        db.add(new_user)
        db.commit()

        expiration = datetime.utcnow() + timedelta(days=7)
        token = jwt.encode(
            {"sub": email_clean, "email": email_clean, "exp": expiration},
            JWT_SECRET,
            algorithm=JWT_ALGORITHM
        )
        return {
            "status": "success",
            "token": token,
            "user": {"email": email_clean, "name": name_str}
        }
    finally:
        db.close()

@app.post("/api/login")
def login(req: LoginRequest):
    email_clean = req.email.strip().lower()
    db = get_db_session()
    try:
        user = db.query(DBUser).filter(DBUser.email == email_clean).first()
        if user and user.password == req.password:
            expiration = datetime.utcnow() + timedelta(days=7)
            token = jwt.encode(
                {"sub": user.email, "email": user.email, "exp": expiration},
                JWT_SECRET,
                algorithm=JWT_ALGORITHM
            )
            return {
                "status": "success",
                "token": token,
                "user": {"email": user.email, "name": user.name}
            }
        raise HTTPException(status_code=401, detail="Invalid email or password")
    finally:
        db.close()

@app.get("/api/verify-token")
def verify_token(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token format")
    token = authorization.split(" ")[1]
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return {"status": "valid", "user": {"email": payload.get("email"), "name": "User"}}
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

class CampaignConfig(BaseModel):
    persona: str = "AI Engineer"
    location: str = "Bengaluru, India"
    datePosted: str = "r86400"
    experienceLevel: str = "2"
    distance: str = "25"
    dailyCap: int = 45
    batchSize: int = 15

def read_logs(process):
    global LIVE_LOGS
    while True:
        line = process.stdout.readline()
        if not line:
            break
        cleaned_line = line.strip()
        if cleaned_line:
            LIVE_LOGS.append(cleaned_line)
            # Keep only the last 100 logs to prevent memory leak
            if len(LIVE_LOGS) > 100:
                LIVE_LOGS.pop(0)

@app.get("/ping")
@app.get("/healthz")
def ping():
    return {"status": "ok", "time": time.time()}

@app.get("/api/db-status")
def db_status():
    from sqlalchemy import text
    from database import engine
    db = get_db_session()
    try:
        db.execute(text("SELECT 1"))
        db_type = "Supabase PostgreSQL" if engine.url.drivername in ["postgresql", "postgres"] else "Local SQLite"
        return {
            "status": "connected",
            "database_engine": db_type,
            "connection_url_scheme": engine.url.drivername
        }
    except Exception as e:
        return {
            "status": "disconnected",
            "error": str(e)
        }
    finally:
        db.close()

@app.get("/api/status")
def get_status():
    global AUTOMATION_PROCESS, LIVE_LOGS
    is_running = AUTOMATION_PROCESS is not None and AUTOMATION_PROCESS.poll() is None
    
    return {
        "isRunning": is_running,
        "logs": LIVE_LOGS
    }

def get_user_email_from_header(authorization: str = Header(None)):
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ")[1]
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
            email = payload.get("email")
            if email:
                return email.strip().lower()
        except Exception:
            pass
    return "vtemp4957@gmail.com"

@app.post("/api/start-campaign")
def start_campaign(config: CampaignConfig, authorization: str = Header(None)):
    global AUTOMATION_PROCESS, LIVE_LOGS
    if AUTOMATION_PROCESS is not None and AUTOMATION_PROCESS.poll() is None:
        return {"status": "already running"}
    
    email = get_user_email_from_header(authorization)

    LIVE_LOGS.append(f"[SYSTEM] Starting sequence for {config.persona} in {config.location} (User: {email})...")
    
    env = os.environ.copy()
    env["SEARCH_KEYWORDS"] = config.persona
    env["LOCATION"] = config.location
    env["DATE_POSTED"] = config.datePosted
    env["EXPERIENCE_LEVEL"] = config.experienceLevel
    env["DISTANCE"] = config.distance
    env["EASY_APPLY"] = config.easyApply
    env["MAX_APPLICATIONS_PER_RUN"] = str(config.dailyCap)
    env["BATCH_SIZE"] = str(config.batchSize)
    env["CURRENT_USER_EMAIL"] = email

    AUTOMATION_PROCESS = subprocess.Popen(
        ["python", "linkedin_easy_apply.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1, # Line buffered
        env=env
    )
    
    # Start thread to read stdout without blocking
    t = threading.Thread(target=read_logs, args=(AUTOMATION_PROCESS,), daemon=True)
    t.start()
    
    return {"status": "started"}

@app.post("/api/stop-campaign")
def stop_campaign():
    global AUTOMATION_PROCESS, LIVE_LOGS
    if AUTOMATION_PROCESS is not None and AUTOMATION_PROCESS.poll() is None:
        AUTOMATION_PROCESS.terminate()
        AUTOMATION_PROCESS = None
        LIVE_LOGS.append("[SYSTEM] Automation sequence stopped.")
        return {"status": "stopped"}
    return {"status": "not running"}

@app.get("/api/analytics")
def get_analytics(authorization: str = Header(None)):
    email = get_user_email_from_header(authorization)
    db = get_db_session()
    try:
        from sqlalchemy import func
        from datetime import date
        
        # Total applied all time
        total_all_time = db.query(DBHistory).filter(DBHistory.user_email == email).count()
        
        # Total applied today (basic string match on timestamp)
        today_str = date.today().strftime("%Y-%m-%d")
        total_today = db.query(DBHistory).filter(DBHistory.user_email == email, DBHistory.timestamp.like(f"{today_str}%")).count()
        
        # Job title distribution
        job_counts = db.query(
            DBHistory.job_title, func.count(DBHistory.id)
        ).filter(DBHistory.user_email == email).group_by(DBHistory.job_title).order_by(func.count(DBHistory.id).desc()).limit(4).all()
        
        distribution = [{"title": j[0] or "Unknown", "count": j[1]} for j in job_counts]
        
        # Daily trends - Optimized to a single query
        fourteen_days_ago_str = (date.today() - timedelta(days=13)).strftime("%Y-%m-%d")
        recent_history = db.query(DBHistory.timestamp).filter(
            DBHistory.user_email == email,
            DBHistory.timestamp >= fourteen_days_ago_str
        ).all()
        
        trend_counts = { (date.today() - timedelta(days=i)).strftime("%Y-%m-%d"): 0 for i in range(13, -1, -1) }
        for row in recent_history:
            day_str = row[0][:10] if row[0] else ""
            if day_str in trend_counts:
                trend_counts[day_str] += 1
                
        trends = []
        for i in range(13, -1, -1):
            d_str = (date.today() - timedelta(days=i)).strftime("%Y-%m-%d")
            display_str = (date.today() - timedelta(days=i)).strftime("%b %d")
            trends.append({"date": display_str, "count": trend_counts[d_str]})
            
        return {
            "total_applied_today": total_today,
            "saved_drafts": 4, 
            "total_applied_all_time": total_all_time,
            "job_title_distribution": distribution,
            "daily_trends": trends
        }
    finally:
        db.close()

@app.get("/api/history")
def get_history(authorization: str = Header(None)):
    email = get_user_email_from_header(authorization)
    db = get_db_session()
    try:
        records = db.query(DBHistory).filter(DBHistory.user_email == email).order_by(DBHistory.id.desc()).all()
        return [
            {
                "timestamp": r.timestamp,
                "job_title": r.job_title,
                "company": r.company,
                "job_url": r.job_url,
                "status": r.status,
                "reason": r.reason
            }
            for r in records
        ]
    finally:
        db.close()

class SettingsModel(BaseModel):
    GROQ_API_KEY: str = ""
    LLM_PROVIDER: str = "groq"
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    GEMINI_MODEL: str = "gemini-2.5-flash"
    OPENAI_MODEL: str = "gpt-4o-mini"

@app.get("/api/settings")
def get_settings():
    env_file = os.path.join(os.path.dirname(__file__), ".env")
    settings = {
        "GROQ_API_KEY": "",
        "LLM_PROVIDER": "groq",
        "GROQ_MODEL": "llama-3.3-70b-versatile",
        "GEMINI_MODEL": "gemini-2.5-flash",
        "OPENAI_MODEL": "gpt-4o-mini"
    }
    if os.path.exists(env_file):
        with open(env_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    k = k.strip()
                    v = v.split("#", 1)[0].strip().strip('"').strip("'")
                    if k in settings:
                        settings[k] = v
    return settings

@app.post("/api/settings")
def update_settings(settings: SettingsModel):
    env_file = os.path.join(os.path.dirname(__file__), ".env")
    
    # Read existing
    lines = []
    if os.path.exists(env_file):
        with open(env_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
            
    new_lines = []
    keys_written = set()
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and "=" in stripped:
            k, _ = stripped.split("=", 1)
            k = k.strip()
            if hasattr(settings, k):
                val = getattr(settings, k)
                new_lines.append(f"{k}={val}\n")
                keys_written.add(k)
            else:
                new_lines.append(line)
        else:
            new_lines.append(line)
            
    for k, v in settings.dict().items():
        if k not in keys_written:
            new_lines.append(f"{k}={v}\n")
            
    with open(env_file, "w", encoding="utf-8") as f:
        f.writelines(new_lines)
        
    return {"status": "success"}

# ==========================================
# SCHEDULE CONFIG & BACKGROUND SCHEDULER
# ==========================================
SCHEDULE_FILE = os.path.abspath("schedule_config.json")

class ScheduleModel(BaseModel):
    enabled: bool = False
    time: str = "10:00"
    persona: str = "AI Engineer"
    location: str = "Bengaluru, India"
    datePosted: str = "r86400"
    experienceLevel: str = "2"
    distance: str = "25"
    easyApply: str = "true"
    dailyCap: int = 45
    batchSize: int = 15

def load_schedule_config(target_file=SCHEDULE_FILE):
    default_config = {
        "enabled": False,
        "time": "10:00",
        "persona": "AI Engineer",
        "location": "Bengaluru, India",
        "datePosted": "r86400",
        "experienceLevel": "2",
        "distance": "25",
        "easyApply": "true",
        "dailyCap": 45,
        "batchSize": 15,
        "lastRunDate": ""
    }
    if os.path.exists(target_file):
        try:
            with open(target_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                default_config.update(data)
        except Exception:
            pass
    return default_config

def save_schedule_config(data: dict, target_file=SCHEDULE_FILE):
    with open(target_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def schedule_worker():
    from datetime import datetime
    while True:
        try:
            config = load_schedule_config()
            if config.get("enabled"):
                target_time = config.get("time", "10:00")
                now = datetime.now()
                today_str = now.strftime("%Y-%m-%d")
                current_time_str = now.strftime("%H:%M")
                
                if current_time_str == target_time and config.get("lastRunDate") != today_str:
                    # Check if process is already running
                    global AUTOMATION_PROCESS, LIVE_LOGS
                    if AUTOMATION_PROCESS is None or AUTOMATION_PROCESS.poll() is not None:
                        LIVE_LOGS.append(f"[SCHEDULE] Triggering daily automated campaign for {config.get('persona')} at {current_time_str}...")
                        
                        env = os.environ.copy()
                        env["SEARCH_KEYWORDS"] = config.get("persona", "AI Engineer")
                        env["LOCATION"] = config.get("location", "Bengaluru, India")
                        env["DATE_POSTED"] = config.get("datePosted", "r86400")
                        env["EXPERIENCE_LEVEL"] = config.get("experienceLevel", "2")
                        env["DISTANCE"] = config.get("distance", "25")
                        env["EASY_APPLY"] = config.get("easyApply", "true")
                        env["MAX_APPLICATIONS_PER_RUN"] = str(config.get("dailyCap", 45))
                        env["BATCH_SIZE"] = str(config.get("batchSize", 15))

                        AUTOMATION_PROCESS = subprocess.Popen(
                            ["python", "linkedin_easy_apply.py"],
                            stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT,
                            text=True,
                            bufsize=1,
                            env=env
                        )
                        t = threading.Thread(target=read_logs, args=(AUTOMATION_PROCESS,), daemon=True)
                        t.start()
                        
                        config["lastRunDate"] = today_str
                        save_schedule_config(config)
        except Exception as e:
            pass
        time.sleep(25)

# Start schedule thread on startup
schedule_thread = threading.Thread(target=schedule_worker, daemon=True)
schedule_thread.start()

@app.get("/api/schedule")
def get_schedule(authorization: str = Header(None)):
    email = get_user_email_from_header(authorization)
    db = get_db_session()
    try:
        sch = db.query(DBSchedule).filter(DBSchedule.user_email == email).first()
        if sch:
            return {
                "enabled": sch.enabled,
                "time": sch.time,
                "persona": sch.persona,
                "location": sch.location,
                "datePosted": sch.date_posted,
                "experienceLevel": sch.experience_level,
                "distance": sch.distance,
                "easyApply": "true",
                "dailyCap": sch.daily_cap,
                "batchSize": sch.batch_size,
                "lastRunDate": sch.last_run_date
            }
        return {
            "enabled": False,
            "time": "10:00",
            "persona": "AI Engineer",
            "location": "Bengaluru, India",
            "datePosted": "r86400",
            "experienceLevel": "2",
            "distance": "25",
            "easyApply": "true",
            "dailyCap": 45,
            "batchSize": 15,
            "lastRunDate": ""
        }
    finally:
        db.close()

@app.post("/api/schedule")
def update_schedule(sch: ScheduleModel, authorization: str = Header(None)):
    email = get_user_email_from_header(authorization)
    db = get_db_session()
    try:
        existing = db.query(DBSchedule).filter(DBSchedule.user_email == email).first()
        if not existing:
            existing = DBSchedule(user_email=email)
            db.add(existing)
        
        existing.enabled = sch.enabled
        existing.time = sch.time
        existing.persona = sch.persona
        existing.location = sch.location
        existing.date_posted = sch.datePosted
        existing.experience_level = sch.experienceLevel
        existing.distance = sch.distance
        existing.daily_cap = sch.dailyCap
        existing.batch_size = sch.batchSize
        db.commit()

        # Sync to local JSON file for the background worker
        save_schedule_config({
            "enabled": existing.enabled,
            "time": existing.time,
            "persona": existing.persona,
            "location": existing.location,
            "datePosted": existing.date_posted,
            "experienceLevel": existing.experience_level,
            "distance": existing.distance,
            "easyApply": sch.easyApply,
            "dailyCap": existing.daily_cap,
            "batchSize": existing.batch_size,
            "lastRunDate": existing.last_run_date
        })

        return {
            "status": "updated",
            "config": {
                "enabled": existing.enabled,
                "time": existing.time,
                "persona": existing.persona,
                "location": existing.location,
                "datePosted": existing.date_posted,
                "experienceLevel": existing.experience_level,
                "distance": existing.distance,
                "easyApply": sch.easyApply,
                "dailyCap": existing.daily_cap,
                "batchSize": existing.batch_size,
                "lastRunDate": existing.last_run_date
            }
        }
    finally:
        db.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
