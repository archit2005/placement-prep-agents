import json
from config import ask_llm


def ask_llm_json(prompt):
    return json.loads(ask_llm(prompt, json_mode=True))


def generate_questions(company_brief, resume_analysis, level, n=5):
    """Create interview questions aimed at the candidate's weak spots."""
    prompt = f"""
You are a technical interviewer at this company:
{company_brief}

Candidate's resume analysis:
{json.dumps(resume_analysis, indent=2)}

Difficulty level: {level}
- "basics" = fundamentals and definitions (candidate is a weak match)
- "advanced" = deeper, scenario-based questions (candidate is a strong match)

Write {n} interview questions. Focus most of them on the candidate's
missing_skills, and match the company's interview style.
Reply ONLY in JSON: {{"questions": ["...", "..."]}}
"""
    return ask_llm_json(prompt)["questions"]


def grade_answer(question, answer):
    """Score the candidate's answer and explain."""
    prompt = f"""
You are a fair but strict interviewer.
Question: {question}
Candidate's answer: {answer}

Reply ONLY in JSON with keys:
- "score": number 0-10
- "good": what was right (1-2 points)
- "missing": what was missing or wrong (1-2 points)
- "model_answer": a short ideal answer (2-4 sentences)
"""
    return ask_llm_json(prompt)