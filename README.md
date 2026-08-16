# LinkedIn Job Application Automation & AI Tailor

This project contains a suite of automation and AI-powered tools designed to streamline the job search and application process. It consists of three main utilities:

1. **LinkedIn Easy Apply Bot (`linkedin_easy_apply.py`)**: A Playwright-based script that automatically searches for jobs on LinkedIn, fills screening questions using `config.py`, uploads your resume, and submits applications in safe batches.
2. **AI Dynamic Screening Answerer (`llm_answerer.py`)**: An intelligent fallback module powered by Groq (`llama-3.3-70b-versatile`). Whenever the bot encounters an unhandled screening question not in `config.py`, it sends your resume context and the question details to Groq to generate the exact factual answer.
3. **AI Resume & Application Tailor (`job_apply.py`)**: A Python utility powered by Groq (`llama-3.3-70b-versatile`) that analyzes your master resume against a target job description to generate a match score, missing keywords, and custom bullet points.

---

## Project Structure

```text
job_apply/
├── chrome_linkedin_profile/   # Stores persistent browser session data (keeps you logged in)
├── job_bot_env/               # Python virtual environment (recommended for development)
├── config.py                  # Central configuration & ANSWER_MAP screening keywords
├── llm_answerer.py            # AI fallback module for answering unhandled questions via Gemini
├── linkedin_easy_apply.py     # Playwright automation script for Easy Apply
├── job_apply.py               # Gemini-powered application optimization script
└── README.md                  # Project documentation (this file)
```

---

## Setup & Installation

### 1. Prerequisites
Ensure you have Python 3.10+ installed on your system.

### 2. Configure Virtual Environment (Optional but Recommended)
If you haven't activated your environment `job_bot_env`, do so now:

*   **Windows (PowerShell)**:
    ```powershell
    .\job_bot_env\Scripts\Activate.ps1
    ```
*   **macOS/Linux**:
    ```bash
    source job_bot_env/bin/activate
    ```

### 3. Install Dependencies
Install the required dependencies for both scripts:
```bash
pip install playwright google-genai
```

### 4. Install Playwright Browsers
Initialize Playwright's Chromium driver (which supports Chrome channel):
```bash
playwright install chromium
```

---

## 1. LinkedIn Easy Apply Bot (`linkedin_easy_apply.py`)

This script automates searching and applying to jobs with the "Easy Apply" badge on LinkedIn.

### Configuration
Open [config.py](file:///c:/Users/vivek%20gupta/Desktop/job_apply/config.py) and configure your settings:

1.  **AI Provider & Model Selection**:
    `LLM_PROVIDER = "groq"` is set as active by default in [config.py](file:///c:/Users/vivek%20gupta/Desktop/job_apply/config.py) (model: `llama-3.3-70b-versatile`).

2.  **API Keys (`.env` file)**:
    Create a `.env` file in the project root directory and add your key:
    ```env
    GROQ_API_KEY=your_groq_api_key_here
    GEMINI_API_KEY=your_gemini_api_key_here
    ```
    The script automatically reads `.env` on launch.

3.  **Search Settings**:
    ```python
    SEARCH_KEYWORDS = "Software Engineer"
    LOCATION = "Bengaluru"
    RESUME_PATH = os.path.abspath("vivek_AI.pdf")  # Path to your PDF resume
    ```
4.  **Screening Answers**: Customize `ANSWER_MAP` with your personal details, expected salary, experience level, and key technology stacks. This configuration is used by `linkedin_easy_apply.py` first, with `llm_answerer.py` handling any unhandled questions.

### How to Run
1.  Place your resume file named `resume.pdf` in the root of the project directory.
2.  Run the script:
    ```bash
    python linkedin_easy_apply.py
    ```
3.  **First Run Login**: On your very first run, a visible Chrome window will open. If you are not logged in, the terminal will prompt you to **log in manually**. Once you log in, the session will be saved in `chrome_linkedin_profile`, and subsequent runs will not require logging in.
4.  The bot will fetch up to 15 job listings per run (configurable in the main loop) to keep operations safe and avoid triggering rate limits.

---

## 2. AI Application Tailor (`job_apply.py`)

This script uses the Groq API (`llama-3.3-70b-versatile`) to customize your resume and extract insights for specific job opportunities.

### Configuration
1. **Get a Groq API Key**: Obtain your API key from console.groq.com.
2. **Set the Environment Variable (`.env` file)**:
   Ensure `GROQ_API_KEY` is set in your `.env` file:
   ```env
   GROQ_API_KEY=gsk_...
   LLM_PROVIDER=groq
   GROQ_MODEL=llama-3.3-70b-versatile
   ```
3.  **Input Data**: Update the `sample_resume` and `sample_job_desc` variables in the `if __name__ == "__main__":` block at the bottom of [job_apply.py](file:///c:/Users/vivek%20gupta/Desktop/job_apply/job_apply.py) with your actual text.

### How to Run
Run the script to output the analysis in your console:
```bash
python job_apply.py
```

---

## Recommended Safety Rules for Playwright (Anti Rate-Limiting)

To protect your LinkedIn account from restrictions and rate limits, the script incorporates the following built-in safety controls (configurable in [config.py](file:///c:/Users/vivek%20gupta/Desktop/job_apply/config.py)):

1. **Daily / Session Cap (`MAX_APPLICATIONS_PER_RUN = 15`)**:
   - Limits applications to a maximum of 15–20 per session or day.
2. **Human-like Delays**:
   - **Form Step Delays (`STEP_DELAY_MIN` = 5.0s, `STEP_DELAY_MAX` = 12.0s)**: Randomized pauses between application modal steps.
   - **Inter-Job Delays (`JOB_DELAY_MIN` = 20.0s, `JOB_DELAY_MAX` = 45.0s)**: Realistic 20–45 second pauses between separate job listings.
3. **Small Batch Execution (`BATCH_SIZE = 8`)**:
   - Limits each run to 5–8 applications (configurable in `config.py`).
   - Run the script in separate short sessions (e.g. 5–8 applications in the morning and 5–8 in the evening) rather than all at once.
4. **Headed Mode with Persistent Context**:
   - Uses `headless=False` and `launch_persistent_context` to preserve session cookies, local storage, and authentic browser fingerprints.
5. **Automatic CAPTCHA & Security Check Detection**:
   - Detects CAPTCHA challenges, reCAPTCHAs, and LinkedIn Security Check pages automatically.
   - Pauses the script **indefinitely** until you manually complete the verification in the opened Chrome browser window.
   - Automatically detects when you complete it and resumes application automation seamlessly.
