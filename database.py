import os
import json
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Integer, Boolean, DateTime, Text
from sqlalchemy.orm import declarative_base, sessionmaker

# 1. Supabase / PostgreSQL Credentials from environment variables
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
DATABASE_URL = os.getenv("DATABASE_URL", "")

# Initialize Supabase Python Client if credentials exist
supabase_client = None
if SUPABASE_URL and SUPABASE_KEY:
    try:
        from supabase import create_client
        supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)
        print("[DATABASE] Supabase SDK Client Initialized")
    except Exception as e:
        print(f"[DATABASE] Supabase SDK warning: {e}")

# Database Engine Selection: PostgreSQL (Supabase Connection String)
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is missing. Supabase PostgreSQL is required.")

db_url = DATABASE_URL
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)
    
engine = create_engine(db_url, pool_pre_ping=True)
print(f"[DATABASE] Connected to Supabase Direct PostgreSQL Database")

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class DBUser(Base):
    __tablename__ = "users"
    email = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class DBHistory(Base):
    __tablename__ = "application_history"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_email = Column(String, nullable=False, index=True)
    timestamp = Column(String)
    job_title = Column(String)
    company = Column(String)
    job_url = Column(Text)
    status = Column(String)
    reason = Column(Text)

class DBSchedule(Base):
    __tablename__ = "schedule_configs"
    user_email = Column(String, primary_key=True)
    enabled = Column(Boolean, default=False)
    time = Column(String, default="10:00")
    persona = Column(String, default="AI Engineer")
    location = Column(String, default="Bengaluru, India")
    date_posted = Column(String, default="r86400")
    experience_level = Column(String, default="2")
    distance = Column(String, default="25")
    daily_cap = Column(Integer, default=45)
    batch_size = Column(Integer, default=15)
    last_run_date = Column(String, default="")

Base.metadata.create_all(bind=engine)

def get_db_session():
    return SessionLocal()

# Auto-migrate legacy JSON records to relational database tables on startup
def init_and_migrate():
    db = SessionLocal()
    try:
        # 1. Migrate users.json
        users_file = os.path.abspath("users.json")
        if os.path.exists(users_file):
            try:
                with open(users_file, "r", encoding="utf-8") as f:
                    u_data = json.load(f)
                    for email, info in u_data.items():
                        existing = db.query(DBUser).filter(DBUser.email == email.lower()).first()
                        if not existing:
                            db.add(DBUser(
                                email=email.lower(),
                                name=info.get("name", "User"),
                                password=info.get("password", "")
                            ))
                    db.commit()
            except Exception as e:
                db.rollback()

        # Ensure default Vivek user exists in DB
        default_v = db.query(DBUser).filter(DBUser.email == "vtemp4957@gmail.com").first()
        if not default_v:
            db.add(DBUser(email="vtemp4957@gmail.com", name="Vivek", password="vivek2175"))
            db.commit()

        # 2. Migrate legacy application_history.json for Vivek
        hist_file = os.path.abspath("application_history.json")
        if os.path.exists(hist_file):
            try:
                with open(hist_file, "r", encoding="utf-8") as f:
                    records = json.load(f)
                    existing_count = db.query(DBHistory).filter(DBHistory.user_email == "vtemp4957@gmail.com").count()
                    if existing_count == 0:
                        for rec in records:
                            db.add(DBHistory(
                                user_email="vtemp4957@gmail.com",
                                timestamp=rec.get("timestamp", ""),
                                job_title=rec.get("job_title", ""),
                                company=rec.get("company", ""),
                                job_url=rec.get("job_url", ""),
                                status=rec.get("status", ""),
                                reason=rec.get("reason", "")
                            ))
                        db.commit()
            except Exception as e:
                db.rollback()
    finally:
        db.close()

init_and_migrate()
