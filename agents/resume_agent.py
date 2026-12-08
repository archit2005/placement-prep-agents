import io
import json
from pypdf import PdfReader
from config import ask_llm


def read_pdf(file):
    """Read text from a PDF. Accepts a file path OR an uploaded file."""
    if isinstance(file, str):          # a filename like "resume.pdf"
        with open(file, "rb") as f:
            data = f.read()
    else:                              # an uploaded file from the website
        data = file.read()

    if not data.startswith(b"%PDF"):
        raise ValueError("That file is not a real PDF. Export it as PDF and try again.")

    reader = PdfReader(io.BytesIO(data))
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text


def analyze_resume(resume_text, job_description):
    """The agent: compares resume to JD and returns structured results."""
    prompt = f"""
You are an experienced tech recruiter.
Compare this candidate's resume with the job description.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}

Reply ONLY in JSON with these keys:
- "match_score": number from 0 to 100
- "matching_skills": list of skills the candidate has that the JD wants
- "missing_skills": list of skills the JD wants that the candidate lacks
- "strengths": 2-3 short points
- "advice": 2-3 short points on what to improve
"""
    return json.loads(ask_llm(prompt, json_mode=True))


# Test it
if __name__ == "__main__":
    resume = read_pdf("resume.pdf")
    jd = read_pdf("jd.pdf")

    if not resume.strip():
        print("⚠️ Could not read text from resume.pdf")
    if not jd.strip():
        print("⚠️ Could not read text from jd.pdf")

    result = analyze_resume(resume, jd)
    print(json.dumps(result, indent=2))