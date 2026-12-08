import os
from dotenv import load_dotenv
from google import genai
from groq import Groq

load_dotenv()

# Primary model (Gemini)
MODEL = "gemini-3.5-flash-lite"
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Fallback model (Groq) - paste a current model name from console.groq.com/docs/models
GROQ_MODEL = "openai/gpt-oss-120b"
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")


def ask_llm(prompt, json_mode=False):
    """Try Gemini first. If it fails for any reason, use Groq."""
    try:
        config = {"response_mime_type": "application/json"} if json_mode else None
        response = client.models.generate_content(
            model=MODEL, contents=prompt, config=config
        )
        return response.text
    except Exception as e:
        print(f"⚠️ Gemini failed ({e}). Switching to Groq...")

    kwargs = {"response_format": {"type": "json_object"}} if json_mode else {}
    response = groq_client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        **kwargs,
    )
    return response.choices[0].message.content