import os

# Automatically load environment variables from .env if present
env_file = os.path.join(os.path.dirname(__file__), ".env")
if os.path.exists(env_file):
    with open(env_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                # Strip inline comments if present
                v = v.split("#", 1)[0].strip().strip('"').strip("'")
                os.environ[k.strip()] = v

# ==========================================
# CONFIGURATION & SCREENING ANSWERS
# ==========================================
USER_DATA_DIR = "./chrome_linkedin_profile"  # Stores your login session locally
SEARCH_KEYWORDS = os.environ.get("SEARCH_KEYWORDS", "Software Engineer")
LOCATION = os.environ.get("LOCATION", "Bengaluru")
DATE_POSTED = os.environ.get("DATE_POSTED", "r86400")
EXPERIENCE_LEVEL = os.environ.get("EXPERIENCE_LEVEL", "2")
DISTANCE = os.environ.get("DISTANCE", "25")
RESUME_PATH = os.path.abspath("vivek_AI.pdf")  # Set to Vivek's PDF resume

# ==========================================
# SAFETY & RATE-LIMITING CONTROLS
# ==========================================
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "8"))                 # Applications per session batch
MAX_APPLICATIONS_PER_RUN = int(os.environ.get("MAX_APPLICATIONS_PER_RUN", "15"))  # Maximum daily upper cap
STEP_DELAY_MIN = 5.0           # Seconds pause between modal form steps (5 to 12s recommended)
STEP_DELAY_MAX = 12.0
JOB_DELAY_MIN = 20.0          # Seconds pause between different job applications (20 to 45s recommended)
JOB_DELAY_MAX = 45.0

# ==========================================
# AI / LLM MODEL & PROVIDER SELECTION
# ==========================================
# Reads settings from .env file (falls back to defaults if not set in .env)
LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "groq")
GROQ_MODEL = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

# Comprehensive answers to common LinkedIn Easy Apply screening questions
ANSWER_MAP = {
    # -------------------------------------------------------------
    # 1. EXPERIENCE, EDUCATION & EMPLOYMENT STATUS
    # -------------------------------------------------------------
    "years of experience": "1",
    "years of hands-on experience": "1",
    "how many years of experience": "1",
    "total experience": "1",
    "work experience": "1",
    "relevant experience": "1",
    "currently working": "Yes",
    "are you currently working": "Yes",
    "currently employed": "Yes",
    "are you currently employed": "Yes",
    "employment status": "Employed",
    "gpa": "7.75",
    "cgpa": "7.75",
    "grade": "7.75",
    "percentage": "77.5",
    "bachelor": "Yes",
    "degree": "Yes",
    "graduation year": "2027",

    # -------------------------------------------------------------
    # 2. CONTACT, LOCATION & PORTFOLIO
    # -------------------------------------------------------------
    # Country Code Dropdowns (Matched first)
    "phone country code": "India (+91)",
    "country phone code": "India (+91)",
    "country/region code": "India (+91)",
    "country code": "India (+91)",
    "calling code": "India (+91)",
    "dialing code": "India (+91)",
    "phone code": "+91",
    "country": "India",

    # 10-Digit Phone Number Text Fields
    "phone number": "9151429036",
    "mobile number": "9151429036",
    "contact number": "9151429036",
    "mobile phone": "9151429036",
    "mobile": "9151429036",
    "phone": "9151429036",

    # General Contact & Location
    "email": "vivekgupta3749@gmail.com",
    "city": "Bengaluru",
    "current location": "Bengaluru",
    "location": "Bengaluru",
    "address": "Kushinagar, Uttar Pradesh",
    "github": "https://github.com",
    "portfolio": "https://portfolio.com",
    "linkedin": "https://linkedin.com",

    # -------------------------------------------------------------
    # 3. COMPENSATION & NOTICE PERIOD
    # -------------------------------------------------------------
    "notice period": "15 days",
    "notice": "15 days",
    "how soon can you start": "Immediately",
    "start date": "Immediately",
    "joining date": "Immediately",
    "days notice": "15",
    "current ctc": "300000",
    "current salary": "300000",
    "current pay": "300000",
    "fixed ctc": "300000",
    "current/last pkg": "3.0",
    "last pkg": "3.0",
    "current pkg": "3.0",
    "pkg": "3.0",
    "package": "3.0",
    "lpa": "3.0",
    "expected ctc": "800000",
    "desired salary": "800000",
    "salary expectation": "800000",
    "expected salary": "800000",
    "target ctc": "800000",

    # -------------------------------------------------------------
    # 4. PROGRAMMING LANGUAGES & BACKEND STACK
    # -------------------------------------------------------------
    "python": "2",
    "c++": "2",
    "cpp": "2",
    "sql": "1",
    "fastapi": "1",
    "node": "1",
    "node.js": "1",
    "express": "1",
    "express.js": "1",
    "rest api": "1",
    "rest apis": "1",
    "microservices": "1",
    "postgresql": "1",
    "mysql": "1",
    "redis": "1",

    # -------------------------------------------------------------
    # 5. AI, ML, GEN AI & LLM STACK
    # -------------------------------------------------------------
    "generative ai": "1",
    "genai": "1",
    "rag": "1",
    "retrieval-augmented generation": "1",
    "langchain": "1",
    "langgraph": "1",
    "llm": "1",
    "llms": "1",
    "ai agents": "1",
    "prompt engineering": "1",
    "amazon bedrock": "1",
    "bedrock": "1",
    "mcp": "1",
    "faiss": "1",
    "chroma": "1",
    "pinecone": "1",
    "scikit-learn": "1",
    "tensorflow": "1",
    "langsmith": "1",
    "guardrails": "1",
    "evals": "1",

    # -------------------------------------------------------------
    # 6. FRONTEND, TOOLS & CLOUD
    # -------------------------------------------------------------
    "docker": "1",
    "git": "1",
    "aws": "1",
    "pytest": "1",
    "react": "1",
    "next.js": "1",
    "javascript": "1",
    "typescript": "1",

    # -------------------------------------------------------------
    # 7. WORK AUTHORIZATION, RELOCATION & PREFERENCES (Yes/No)
    # -------------------------------------------------------------
    "sponsorship": "No",
    "visa sponsorship": "No",
    "require sponsorship": "No",
    "authorized to work": "Yes",
    "legally authorized": "Yes",
    "work authorization": "Yes",
    "eligible to work": "Yes",
    "commute": "Yes",
    "willing to commute": "Yes",
    "hybrid": "Yes",
    "remote": "Yes",
    "relocate": "Yes",
    "willing to relocate": "Yes",
    "relocation": "Yes",
    "background check": "Yes",
    "drug test": "Yes",
    "security clearance": "No"
}
