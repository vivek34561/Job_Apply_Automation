import os
import json
import urllib.request
from config import ANSWER_MAP, GROQ_MODEL, LLM_PROVIDER, GEMINI_MODEL, OPENAI_MODEL

def _call_groq(prompt: str) -> str:
    """Calls Groq API via HTTP REST request."""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable is not set in .env or environment.")

    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }
    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": "You are an expert technical career advisor."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.2
    }

    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        result = json.loads(resp.read().decode('utf-8'))
        return result["choices"][0]["message"]["content"].strip()

def tailor_application(master_resume: str, job_description: str) -> str:
    prompt = f"""
You are an expert technical career advisor.
Analyze the provided Master Resume against the Target Job Description.

MASTER RESUME:
{master_resume}

TARGET JOB DESCRIPTION:
{job_description}

CANDIDATE INFO & PREFERENCES:
{ANSWER_MAP}

Deliver the following:
1. Match Score (out of 100) and missing high-priority technical keywords.
2. 3 Tailored Resume Experience Bullet Points (optimized with quantified impact and matching keywords).
3. 3-sentence personalized Cover Letter / Summary statement.
4. Suggested answers for typical screening questions (e.g., "Why are you interested in this role?", "Describe your experience with their primary tech stack"). Keep in mind the CANDIDATE INFO & PREFERENCES above for details like experience years, notice period, and salary expectations.
"""
    return _call_groq(prompt)

if __name__ == "__main__":
    sample_resume = """
    Vivek Kumar Gupta - Software Development & AI Engineer (IIIT Bhagalpur, CGPA: 7.75)
    SDE Intern at Yulu Bikes Pvt. Ltd. (Jun 2026 - Present) | Freelance AI Response Evaluator at Outlier.
    Technical Skills: Python, C++, SQL, FastAPI, Node.js, Express.js, PostgreSQL, Redis, LangChain, LangGraph, RAG, Amazon Bedrock, MCP, Docker, AWS.
    Built production-grade chatbots, Adaptive RAG systems with LangGraph/FastAPI/FAISS, and AI CRM systems.
    """
    
    sample_job_desc = """
    Backend / AI Engineer - Bengaluru.
    Requirements: Proficiency in Python, FastAPI, Node.js, building scalable REST APIs,
    experience with LangChain/LangGraph, LLM integration, PostgreSQL/Redis, and Docker.
    """

    print(f"Generating tailored application insights using Groq ({GROQ_MODEL})...")
    analysis = tailor_application(sample_resume, sample_job_desc)
    print("\n" + "=" * 50)
    print(analysis)
    print("=" * 50)