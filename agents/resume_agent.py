import io
import json
from pypdf import PdfReader
from docx import Document
from config import ask_llm


def read_document(file):
    """Read text from a PDF or Word (.docx) file.
    Accepts a file path OR an uploaded file. The type is detected from the
    file's first bytes (its signature), not from its name."""
    if isinstance(file, str):          # a filename like "resume.pdf"
        with open(file, "rb") as f:
            data = f.read()
    else:                              # an uploaded file from the website
        data = file.read()

    if data.startswith(b"%PDF"):                       # PDF
        reader = PdfReader(io.BytesIO(data))
        return "".join(page.extract_text() or "" for page in reader.pages)

    if data.startswith(b"PK"):                         # .docx (a zip of XML files)
        doc = Document(io.BytesIO(data))
        parts = [p.text for p in doc.paragraphs]
        for table in doc.tables:                       # resumes often use tables
            for row in table.rows:
                parts.append(" | ".join(cell.text for cell in row.cells))
        return "\n".join(parts)

    if data.startswith(b"\xd0\xcf\x11\xe0"):            # old Word 97-2003 .doc
        raise ValueError("Old .doc files aren't supported. Open it in Word or Google Docs "
                         "and save it as .docx or PDF.")

    raise ValueError("Please upload a PDF or Word (.docx) file.")


# Older name, kept so existing code keeps working
read_pdf = read_document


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
    resume = read_document("resume.pdf")
    jd = read_document("jd.pdf")

    if not resume.strip():
        print("⚠️ Could not read text from resume.pdf")
    if not jd.strip():
        print("⚠️ Could not read text from jd.pdf")

    result = analyze_resume(resume, jd)
    print(json.dumps(result, indent=2))