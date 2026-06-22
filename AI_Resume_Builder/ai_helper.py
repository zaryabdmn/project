import json
import os
import re


ACTION_WORDS = [
    "developed",
    "designed",
    "implemented",
    "improved",
    "managed",
    "analyzed",
    "optimized",
    "delivered",
]


ROLE_SKILLS = {
    "developer": ["Python", "Flask", "SQLite", "JavaScript", "Git", "REST APIs"],
    "designer": ["UI Design", "Figma", "Prototyping", "Typography", "User Research"],
    "data": ["Python", "SQL", "Excel", "Data Cleaning", "Dashboards", "Visualization"],
    "marketing": ["Content Strategy", "SEO", "Analytics", "Campaign Planning"],
    "teacher": ["Lesson Planning", "Communication", "Assessment", "Classroom Management"],
}


RESUME_CONTENT_FIELDS = [
    "career_objective",
    "education",
    "experience",
    "projects",
    "skills",
    "certifications",
    "languages",
    "interests",
]


def _text(resume):
    return " ".join(str(resume.get(k, "") or "").lower() for k in resume.keys())


def suggest_summary(resume):
    name = resume.get("full_name") or "Motivated candidate"
    skills = [s.strip() for s in (resume.get("skills") or "").replace("\n", ",").split(",") if s.strip()]
    top_skills = ", ".join(skills[:4]) if skills else "problem solving, communication, and continuous learning"
    return (
        f"{name} is a motivated professional with practical experience in {top_skills}. "
        "Skilled at learning quickly, completing responsibilities on time, and presenting work clearly. "
        "Looking for an opportunity to contribute to a professional team and grow through real projects."
    )


def suggest_skills(resume):
    body = _text(resume)
    suggestions = set()
    for keyword, skills in ROLE_SKILLS.items():
        if keyword in body:
            suggestions.update(skills)
    if not suggestions:
        suggestions.update(["Communication", "Teamwork", "Problem Solving", "Time Management", "MS Office"])
    existing = {s.strip().lower() for s in (resume.get("skills") or "").replace("\n", ",").split(",")}
    return [skill for skill in sorted(suggestions) if skill.lower() not in existing]


def improvement_tips(resume):
    tips = []
    if len((resume.get("career_objective") or "").strip()) < 80:
        tips.append("Add a stronger professional summary with your target role, top skills, and career goal.")
    if len((resume.get("experience") or "").strip()) < 80:
        tips.append("Add measurable work or internship achievements, preferably starting with action verbs.")
    if len((resume.get("projects") or "").strip()) < 60:
        tips.append("Include academic or personal projects with tools used and the problem solved.")
    if len((resume.get("skills") or "").split(",")) < 5:
        tips.append("Add at least five relevant technical or soft skills.")
    combined = _text(resume)
    if not any(word in combined for word in ACTION_WORDS):
        tips.append("Use action words like developed, designed, implemented, improved, or managed.")
    if not tips:
        tips.append("Your resume has a good structure. Review spelling and keep bullet points concise.")
    return tips


def build_suggestions(resume):
    return {
        "summary": suggest_summary(resume),
        "skills": suggest_skills(resume),
        "tips": improvement_tips(resume),
    }


def _extract_json(text):
    text = (text or "").strip()
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL | re.IGNORECASE)
    if fenced:
        text = fenced.group(1)
    else:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            text = text[start : end + 1]
    return json.loads(text)


def _merge_generated_resume(original, generated):
    merged = dict(original)
    for field in RESUME_CONTENT_FIELDS:
        value = str(generated.get(field, "") or "").strip()
        if value:
            merged[field] = value

    if not merged.get("title"):
        merged["title"] = str(generated.get("title", "") or "Professional Resume").strip()
    if not merged.get("template"):
        merged["template"] = "classic"

    return merged


def generate_resume_with_gemini(resume):
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing. Add it to your environment and restart Flask.")

    try:
        from google import genai
    except ImportError as exc:
        raise RuntimeError("Gemini SDK is not installed. Run: pip install -r requirements.txt") from exc

    model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash").strip() or "gemini-3.5-flash"
    client = genai.Client(api_key=api_key)
    input_json = json.dumps(resume, ensure_ascii=True, indent=2)
    prompt = f"""
You are an expert resume writer.

Create or improve a professional resume using the user's existing details.
Preserve factual information. Do not invent phone numbers, email addresses, companies, degrees, dates, links, or certifications.
If the user gave limited details, write polished but honest entry-level content.
Use concise resume language, action verbs, and plain text only.

Return only valid JSON with exactly these keys:
{{
  "title": "",
  "career_objective": "",
  "education": "",
  "experience": "",
  "projects": "",
  "skills": "",
  "certifications": "",
  "languages": "",
  "interests": ""
}}

Formatting rules:
- "skills" should be comma-separated.
- Other fields may use short bullet-style lines separated by newlines.
- Keep each section useful for a one-page resume.

User resume data:
{input_json}
""".strip()

    response = client.models.generate_content(model=model, contents=prompt)
    generated = _extract_json(response.text)
    return _merge_generated_resume(resume, generated)
