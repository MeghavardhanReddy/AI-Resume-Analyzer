import re

# Master Skill Database
SKILLS = {
    "python", "java", "c", "c++", "sql", "mysql",
    "flask", "django", "html", "css", "javascript",
    "react", "node.js", "git", "github",
    "docker", "kubernetes", "aws", "azure",
    "machine learning", "deep learning",
    "tensorflow", "pytorch", "pandas",
    "numpy", "opencv", "rest api",
    "linux", "mongodb"
}


def preprocess(text):
    return re.sub(r"\s+", " ", text.lower())


def extract_skills(text):
    text = preprocess(text)

    found_skills = set()

    for skill in SKILLS:
        pattern = r"(?<![\w.+#-])" + re.escape(skill.lower()) + r"(?![\w.+#-])"
        if re.search(pattern, text):
            found_skills.add(skill)

    return found_skills


def calculate_ats_score(resume_text, job_description):

    resume_skills = extract_skills(resume_text)

    jd_skills = extract_skills(job_description)

    matched = resume_skills.intersection(jd_skills)

    missing = jd_skills - resume_skills

    if len(jd_skills) == 0:
        score = 0
    else:
        score = round((len(matched) / len(jd_skills)) * 100)

    return {
        "score": score,
        "resume_skills": sorted(resume_skills),
        "jd_skills": sorted(jd_skills),
        "matched": sorted(matched),
        "missing": sorted(missing)
    }


def _has_any(text, terms):
    return any(term in text for term in terms)


def _status_for(score):
    if score >= 85:
        return "pass"
    if score < 50:
        return "issue"
    return "warning"


def build_resume_checks(resume_text, job_description, ats_result):
    text = preprocess(resume_text)
    word_count = len(resume_text.split())
    skill_count = len(ats_result.get("resume_skills", []))
    jd_skill_count = len(ats_result.get("jd_skills", []))
    matched_count = len(ats_result.get("matched", []))

    contact_score = 40
    if re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", resume_text):
        contact_score += 30
    if re.search(r"(?:\+?\d[\s-]?){8,}", resume_text):
        contact_score += 20
    if re.search(r"linkedin|github|portfolio", text):
        contact_score += 10

    education_score = 45
    if _has_any(text, ["education", "university", "college", "degree", "bachelor", "master", "b.tech", "m.tech"]):
        education_score += 30
    if re.search(r"\b(20\d{2}|19\d{2})\b", text):
        education_score += 15
    if _has_any(text, ["cgpa", "gpa", "grade"]):
        education_score += 10

    formatting_score = 55
    if 250 <= word_count <= 900:
        formatting_score += 20
    if _has_any(text, ["experience", "projects", "skills", "education"]):
        formatting_score += 15
    if re.search(r"\b(achieved|built|developed|created|improved|managed|designed)\b", text):
        formatting_score += 10

    skills_score = min(100, 35 + skill_count * 8 + matched_count * 5)

    experience_score = 45
    if _has_any(text, ["experience", "internship", "developer", "engineer", "company", "worked"]):
        experience_score += 25
    if _has_any(text, ["project", "projects"]):
        experience_score += 15
    if re.search(r"\b\d+%|\b\d+\+|\b\d+\s*(users|clients|projects|months|years)\b", text):
        experience_score += 15

    ats_score = ats_result.get("score", 0)
    keyword_score = 45 if jd_skill_count else 60
    if jd_skill_count:
        keyword_score += round((matched_count / jd_skill_count) * 45)
    keyword_score += min(10, skill_count)

    summary_score = 50
    if _has_any(text, ["summary", "profile", "objective"]):
        summary_score += 25
    if re.search(r"\b(flask|python|developer|engineer|analyst|machine learning)\b", text):
        summary_score += 15
    if word_count >= 200:
        summary_score += 10

    checks = [
        {
            "name": "Education",
            "icon": "mortarboard",
            "score": min(100, education_score),
            "detail": "Degree, institution, and academic signals are reviewed."
        },
        {
            "name": "Formatting",
            "icon": "stars",
            "score": min(100, formatting_score),
            "detail": "Structure, length, and section readability are reviewed."
        },
        {
            "name": "Contact Information",
            "icon": "person-vcard",
            "score": min(100, contact_score),
            "detail": "Email, phone, and professional links are checked."
        },
        {
            "name": "Skills Section",
            "icon": "lightning-charge",
            "score": min(100, skills_score),
            "detail": "Technical skills are compared with the role."
        },
        {
            "name": "Work Experience",
            "icon": "building",
            "score": min(100, experience_score),
            "detail": "Experience, projects, and measurable impact are reviewed."
        },
        {
            "name": "ATS Compatibility",
            "icon": "robot",
            "score": ats_score,
            "detail": "Resume keywords are matched with the job description."
        },
        {
            "name": "Keywords",
            "icon": "search",
            "score": min(100, keyword_score),
            "detail": "Important role keywords and missing terms are reviewed."
        },
        {
            "name": "Professional Summary",
            "icon": "briefcase",
            "score": min(100, summary_score),
            "detail": "Opening positioning and role alignment are reviewed."
        },
    ]

    for check in checks:
        check["status"] = _status_for(check["score"])
        if check["status"] == "pass":
            check["message"] = "Looking good. No major issues found."
        elif check["status"] == "issue":
            check["message"] = "Needs attention before applying."
        else:
            check["message"] = "Some improvements recommended."

    counts = {
        "pass": sum(1 for check in checks if check["status"] == "pass"),
        "warning": sum(1 for check in checks if check["status"] == "warning"),
        "issue": sum(1 for check in checks if check["status"] == "issue"),
    }

    return checks, counts
