import os
import re
import json
import urllib.request
from config import LLM_PROVIDER, GEMINI_MODEL, GROQ_MODEL, OPENAI_MODEL

try:
    from google import genai
except ImportError:
    genai = None

# Cache LLM responses to avoid redundant API calls
_LLM_CACHE = {}

# Candidate Master Context derived from resume & preferences
CANDIDATE_RESUME_CONTEXT = """
CANDIDATE PROFILE:
Name: Vivek Kumar Gupta
Location: Kushinagar, Uttar Pradesh, India (Current Location: Bengaluru)
Email: vivekgupta3749@gmail.com
Phone: +91 9151429036
Education: IIIT Bhagalpur (2023 - 2027), B.Tech in Mathematics and Computing (CGPA: 7.75)

SUMMARY:
Software Development and AI Engineer with experience building AI applications and scalable backend systems using Python, FastAPI, LangGraph, RAG, Amazon Bedrock, and MCP. Currently working as an SDE Intern at Yulu.

TECHNICAL SKILLS:
- Languages: Python (2 yrs), C++ (2 yrs), SQL (1 yr)
- Backend: FastAPI (1 yr), Node.js (1 yr), Express.js (1 yr), REST APIs, PostgreSQL, MySQL, Redis
- Generative AI & LLM: LangChain, LangGraph, Amazon Bedrock, MCP, RAG, AI Agents, Prompt Engineering
- LLM Engineering: LangSmith, Guardrails, Evals, Observability
- ML & Vector DB: Scikit-learn, TensorFlow, FAISS, Chroma, Pinecone
- Tools & Cloud: Docker, Git, AWS, Pytest, Next.js

WORK EXPERIENCE:
1. Yulu Bikes Pvt. Ltd. - Software Development Engineer Intern (Jun 2026 - Present)
   - Developed 5+ REST APIs using Node.js, Express.js, PostgreSQL, and Redis for logistics applications in microservices architecture.
   - Designed Redis + Lua-based Round Robin assignment engine for alert routing & queues.
2. Outlier - AI Response Evaluator (Freelance, Mar 2025 - Jul 2025)
   - Evaluated 500+ LLM responses for hallucinations, reasoning errors, and safety across coding tasks.

PROJECTS:
- Intelligent Customer Support Chatbot (LangGraph, FastAPI, FAISS, Groq LLM)
- Adaptive-RAG System (LangGraph, LangChain, FastAPI, Docker, Pytest)
- LeadFlow CRM (FastAPI, Next.js, PostgreSQL)

PREFERENCES & LOGISTICS:
- Notice Period: 15 days (Immediate/Short notice)
- Total Work Experience: 1 year
- Current CTC / PKG: 300,000 INR (3.0 LPA)
- Expected CTC / PKG: 800,000 INR (8.0 LPA)
- Authorized to work: Yes
- Requires Visa Sponsorship: No
- Willing to Commute / Hybrid / Remote / Relocate: Yes
"""

def _call_gemini(prompt: str) -> str:
    """Calls Gemini model via Google GenAI SDK."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not set.")
    client = genai.Client()
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
    )
    return response.text.strip()

def _call_groq(prompt: str) -> str:
    """Calls Groq API via HTTP REST request."""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable is not set.")

    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }
    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": "You are a factual job application form assistant."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1
    }

    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        result = json.loads(resp.read().decode('utf-8'))
        return result["choices"][0]["message"]["content"].strip()

def _call_openai(prompt: str) -> str:
    """Calls OpenAI API via HTTP REST request."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable is not set.")

    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": OPENAI_MODEL,
        "messages": [
            {"role": "system", "content": "You are a factual job application form assistant."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1
    }

    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        result = json.loads(resp.read().decode('utf-8'))
        return result["choices"][0]["message"]["content"].strip()

def generate_answer_with_llm(question_text: str, field_type: str = "text", options: list = None) -> str:
    """
    Generates an answer to unhandled screening questions using the configured LLM provider.
    
    Args:
        question_text (str): The label or prompt of the question.
        field_type (str): "text", "number", "dropdown", "radio", or "textarea".
        options (list): List of option strings if field is a dropdown or radio button group.
    
    Returns:
        str: The generated answer string.
    """
    cache_key = f"{question_text.lower().strip()}_{field_type}_{tuple(options) if options else ''}"
    if cache_key in _LLM_CACHE:
        return _LLM_CACHE[cache_key]

    options_str = f"Available Options: {options}" if options else "No pre-defined options. Provide a direct answer."

    prompt = f"""
You are an intelligent job application assistant answering a screening question on behalf of a job candidate.

{CANDIDATE_RESUME_CONTEXT}

SCREENING QUESTION DETAILS:
Question Label: "{question_text}"
Field Type: {field_type}
{options_str}

STRICT OUTPUT RULES:
1. If 'Available Options' are provided, your output MUST BE EXACTLY ONE of the strings from the provided options list. Do not alter casing or wording.
2. If Field Type is 'number', return ONLY a single numeric value (e.g. 1, 3.0, 7.75) without text or units.
3. If Field Type is 'text' or 'textarea', keep the response concise, factual, professional, and matching the resume context (maximum 1-2 short sentences or numbers).
4. Do not include markdown, quotes, explanations, or extra commentary. Output ONLY the raw answer value.
"""

    provider = (LLM_PROVIDER or "groq").lower().strip()
    try:
        if provider == "gemini":
            answer = _call_gemini(prompt)
            print(f"[Gemini LLM ({GEMINI_MODEL})] Question: '{question_text}' -> Answer: '{answer}'")
        elif provider == "openai":
            answer = _call_openai(prompt)
            print(f"[OpenAI LLM ({OPENAI_MODEL})] Question: '{question_text}' -> Answer: '{answer}'")
        else:
            answer = _call_groq(prompt)
            print(f"[Groq LLM ({GROQ_MODEL})] Question: '{question_text}' -> Answer: '{answer}'")

        # Clean up surrounding quotes
        answer = re.sub(r'^["\']|["\']$', '', answer).strip()
        
        # Strip text/units if field type is numeric
        if field_type in ["number", "tel"]:
            nums = re.findall(r'\d+(?:\.\d+)?', answer)
            if nums:
                answer = nums[0]

        # Validate against options list if options were provided
        if options:
            matched_option = _find_best_matching_option(answer, options)
            if matched_option:
                answer = matched_option

        _LLM_CACHE[cache_key] = answer
        return answer

    except Exception as e:
        print(f"[WARNING] LLM provider '{provider}' failed for '{question_text}': {e}. Using fallback.")
        fallback = _fallback_answer(question_text, field_type, options)
        _LLM_CACHE[cache_key] = fallback
        return fallback

def _find_best_matching_option(llm_output: str, options: list) -> str:
    """Finds the closest matching option string from the provided list."""
    llm_lower = llm_output.lower().strip()
    
    # Exact match check
    for opt in options:
        if opt.lower().strip() == llm_lower:
            return opt

    # Substring match check
    for opt in options:
        if llm_lower in opt.lower() or opt.lower() in llm_lower:
            return opt

    return options[0] if options else llm_output

def _fallback_answer(question_text: str, field_type: str, options: list) -> str:
    """Provides a safe default fallback answer if LLM APIs are unavailable."""
    q_lower = question_text.lower()
    
    if options:
        for opt in options:
            if "yes" in opt.lower() and any(w in q_lower for w in ["authorized", "work", "experience", "commute", "relocate", "degree"]):
                return opt
            if "no" in opt.lower() and any(w in q_lower for w in ["sponsorship", "visa", "clearance"]):
                return opt
        return options[0]
        
    if field_type in ["number", "tel"] or any(w in q_lower for w in ["pkg", "package", "salary", "ctc", "lpa", "experience", "years"]):
        if any(w in q_lower for w in ["pkg", "package", "salary", "ctc", "lpa"]):
            return "3.0"
        return "1.0"
        
    if any(w in q_lower for w in ["sponsorship", "visa"]):
        return "No"
        
    return "Yes"
