import os
from google import genai
from dotenv import load_dotenv

load_dotenv()


def _build_local_feedback(resume_text, job_description, ats_score, ats_result):
    matched = ats_result.get("matched", [])
    missing = ats_result.get("missing", [])
    resume_word_count = len(resume_text.split())
    jd_word_count = len(job_description.split())

    strengths = []
    if matched:
        strengths.append(f"Matches key skills: {', '.join(matched)}.")
    if resume_word_count >= 250:
        strengths.append("Provides enough resume content for a meaningful review.")
    if not strengths:
        strengths.append("The resume was parsed successfully and can be compared against the role.")

    weaknesses = []
    if missing:
        weaknesses.append(f"Missing job-description skills: {', '.join(missing)}.")
    if ats_score < 60:
        weaknesses.append("The ATS score is below the recommended target for a focused application.")
    if jd_word_count < 30:
        weaknesses.append("The job description is short, so matching confidence is limited.")
    if not weaknesses:
        weaknesses.append("No major gaps were detected from the configured skill set.")

    suggestions = [
        "Add role-specific keywords naturally in the summary, skills, and project bullets.",
        "Quantify impact with metrics such as percentages, time saved, revenue, accuracy, or scale.",
        "Mirror the job title and top required skills where they truthfully match your experience.",
    ]
    if missing:
        suggestions.insert(0, f"Prioritize adding truthful evidence for: {', '.join(missing)}.")

    return "\n".join([
        "Strengths:",
        *[f"- {item}" for item in strengths],
        "",
        "Weaknesses:",
        *[f"- {item}" for item in weaknesses],
        "",
        "Suggestions:",
        *[f"- {item}" for item in suggestions],
        "",
        "Professional Summary:",
        (
            "Position the candidate as a targeted match by leading with the strongest relevant "
            "skills, then backing them with measurable project or work outcomes."
        ),
    ])


def analyze_resume(resume_text, job_description, ats_score, ats_result=None):
    ats_result = ats_result or {}
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return _build_local_feedback(resume_text, job_description, ats_score, ats_result)

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are an expert ATS Resume Reviewer.

Resume:
{resume_text}

Job Description:
{job_description}

Current ATS Score:
{ats_score}

Return your response in this format:

Strengths:
- ...

Weaknesses:
- ...

Suggestions:
- ...

Professional Summary:
...
"""

    try:
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=prompt
        )
    except Exception:
        return _build_local_feedback(resume_text, job_description, ats_score, ats_result)

    return response.text or _build_local_feedback(
        resume_text,
        job_description,
        ats_score,
        ats_result
    )
