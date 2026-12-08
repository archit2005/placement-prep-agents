# placement-prep-agents

https://placementbuddy.streamlit.app
A multi-agent AI interview coach. Upload your resume and a job description, enter a company,
and three AI agents work together to research the company, find your skill gaps,
and run a graded mock interview tuned to your level.

![Home](docs/home.png)
![Interview](docs/interview.png)

## How it works

```mermaid
graph LR
    A[Research Agent<br/>web search tool loop] --> B[Resume Agent<br/>resume vs JD analysis]
    B --> C{Match score < 50?}
    C -->|Yes| D[Interviewer<br/>basic questions]
    C -->|No| E[Interviewer<br/>advanced questions]
    D --> F[Graded mock interview]
    E --> F
```

- **Research Agent** decides its own web searches (Tavily), reads the results, and writes a sourced company brief covering key products, recent news and the interview process.
- **Resume Agent** compares the resume with the JD and returns a match score, matching and missing skills, and advice as structured JSON.
- **Interviewer Agent** generates questions focused on the candidate's missing skills and grades each answer with feedback and a stronger model answer.
- **Coordinator (LangGraph)**: agents share state in a graph; a conditional edge picks question difficulty from the match score, and node updates are streamed to the UI as live progress.

## Engineering highlights

- Multi-agent orchestration with **LangGraph** (shared state, conditional routing, streamed node updates)
- Autonomous **tool calling**: the research agent chooses what and when to search, and every brief lists its sources
- **LLM failover**: Gemini primary with automatic fallback to Groq, verified with failure injection
- **Graceful degradation**: if research fails, the rest of the pipeline still runs
- PDF validation by file signature (magic bytes), not file extension
- Click-reactive **WebGL water ripple** background, served through Streamlit static files
- Interview UX: skip option, colour-coded scores, and a revision list of weak and skipped topics

## Tech stack

Python · LangGraph · Gemini API · Groq · Tavily · Streamlit · pypdf

## Project structure

```
placement-prep-agents/
├── agents/
│   ├── research_agent.py      # web search tool loop + sourced brief
│   ├── resume_agent.py        # PDF reading + resume vs JD analysis
│   └── interviewer_agent.py   # question generation + answer grading
├── coordinator.py             # LangGraph state graph
├── config.py                  # API keys + Gemini→Groq failover
├── app.py                     # Streamlit web app
├── main.py                    # terminal version
├── style.css                  # fonts and UI styling
├── static/pond.jpg            # background image
└── .streamlit/config.toml     # theme + static file serving
```

## Run locally

```bash
git clone <your repo url>
cd placement-prep-agents
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project folder:

```
GEMINI_API_KEY=...
GROQ_API_KEY=...
TAVILY_API_KEY=...
```

Run the web app:

```bash
https://placementbuddy.streamlit.app
```

Or the terminal version:

```bash
python3 main.py
```

## Future improvements

- Follow-up questions when an answer scores low (a loop in the graph)
- Voice answers with speech-to-text
- Saving past interviews to track progress over time