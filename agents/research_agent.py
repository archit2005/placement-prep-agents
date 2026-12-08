from google.genai import types
from tavily import TavilyClient
from config import client, MODEL, TAVILY_API_KEY

tavily = TavilyClient(api_key=TAVILY_API_KEY)
search_log = []   # which searches the agent chose
source_log = []   # which websites it read


def search_web(query: str) -> str:
    """Search the web for up-to-date information about a company.

    Args:
        query: What to search for, e.g. 'Infosys fresher interview process'.
    """
    search_log.append(query)
    try:
        results = tavily.search(query=query, max_results=3)
    except Exception as e:
        return f"Search failed: {e}"

    text = []
    for r in results["results"]:
        source_log.append({"title": r["title"], "url": r["url"]})
        text.append(f"{r['title']} ({r['url']}): {r['content']}")
    return "\n\n".join(text)


def research_company(company):
    """The agent: decides what to search, reads results, writes a brief."""
    search_log.clear()
    source_log.clear()

    prompt = f"""
You are a placement research assistant helping a fresher prepare for {company}.
Use the search_web tool as many times as you need to find:
1. What {company} does (domain, who its customers are)
2. Key products and platforms: specific NAMED products, platforms or services
   (e.g. "Infosys Topaz - enterprise AI platform"), with one line each on what it does
3. Recent news about {company}
4. Their interview process and typical questions for freshers

Do a separate search for products if your first searches don't name specific ones.
Search again if anything is missing.
Then write a brief (under 350 words) with these 4 headings.
For products, use a bullet list: "Product name - what it does".
Only use facts from the search results.
"""
    chat = client.chats.create(
        model=MODEL,
        config=types.GenerateContentConfig(tools=[search_web]),
    )
    response = chat.send_message(prompt)
    return response.text, list(search_log), list(source_log)


if __name__ == "__main__":
    brief, searches, sources = research_company("Infosys")
    print("🔍 Searches the agent chose:", searches)
    print("\n🌐 Websites it read:")
    for s in sources:
        print(f"  - {s['title']}: {s['url']}")
    print()
    print(brief)