from typing import TypedDict
from langgraph.graph import StateGraph, END

from agents.research_agent import research_company
from agents.resume_agent import analyze_resume
from agents.interviewer_agent import generate_questions


# 1. Shared state: the whiteboard every agent reads from and writes to
class PrepState(TypedDict, total=False):
    company: str
    resume_text: str
    jd_text: str
    num_questions: int
    company_brief: str
    searches: list
    sources: list
    resume_analysis: dict
    level: str
    questions: list


# 2. Nodes: each runs one agent and returns what it adds to the state
def research_node(state):
    try:
        brief, searches, sources = research_company(state["company"])
    except Exception as e:
        brief, searches, sources = f"Research unavailable ({e}).", [], []
    return {"company_brief": brief, "searches": searches, "sources": sources}


def resume_node(state):
    analysis = analyze_resume(state["resume_text"], state["jd_text"])
    return {"resume_analysis": analysis}


def basic_questions_node(state):
    qs = generate_questions(
        state["company_brief"],
        state["resume_analysis"],
        "basics",
        n=state.get("num_questions", 5),
    )
    return {"level": "basics", "questions": qs}


def advanced_questions_node(state):
    qs = generate_questions(
        state["company_brief"],
        state["resume_analysis"],
        "advanced",
        n=state.get("num_questions", 5),
    )
    return {"level": "advanced", "questions": qs}


# 3. Router: picks the path based on the match score
def route_by_score(state):
    score = int(state["resume_analysis"].get("match_score", 0))
    return "basics" if score < 50 else "advanced"


# 4. Build the graph
graph = StateGraph(PrepState)
graph.add_node("research", research_node)
graph.add_node("resume", resume_node)
graph.add_node("basic_questions", basic_questions_node)
graph.add_node("advanced_questions", advanced_questions_node)

graph.set_entry_point("research")
graph.add_edge("research", "resume")
graph.add_conditional_edges(
    "resume",
    route_by_score,
    {"basics": "basic_questions", "advanced": "advanced_questions"},
)
graph.add_edge("basic_questions", END)
graph.add_edge("advanced_questions", END)

prep_app = graph.compile()