import os
import json
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def read_pdf(pdf_path):
    """Turn any PDF (resume or JD) into plain text."""
    reader = PdfReader(pdf_path)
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
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={"response_mime_type": "application/json"},  # forces JSON output
    )
    return json.loads(response.text)


# Test it
if __name__ == "__main__":
    resume = read_pdf("resume.pdf")
    jd = read_pdf("jd.pdf")

    # Quick check: warn if a PDF had no readable text (e.g. a scanned image)
    if not resume.strip():
        print("⚠️ Could not read text from resume.pdf")
    if not jd.strip():
        print("⚠️ Could not read text from jd.pdf")

    result = analyze_resume(resume, jd)
    print(json.dumps(result, indent=2))