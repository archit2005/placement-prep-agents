from agents.resume_agent import read_document
from agents.interviewer_agent import grade_answer
from coordinator import prep_app

company = input("Company name: ")
num_questions = int(input("How many questions? (press Enter for 5): ") or 5)

resume_text = read_document("resume.pdf")
jd_text = read_document("jd.pdf")

print("\n⏳ Agents working...\n")
result = prep_app.invoke({
    "company": company,
    "resume_text": resume_text,
    "jd_text": jd_text,
    "num_questions": num_questions,
})

print("🔍 Searches made:", result["searches"])
print("🌐 Sources:")
for s in result["sources"]:
    print(f"  - {s['title']}: {s['url']}")
print("\n🏢 Company brief:\n", result["company_brief"])
print("\n📄 Match score:", result["resume_analysis"]["match_score"])
print("Missing skills:", result["resume_analysis"]["missing_skills"])
print(f"\n🎯 Interview level chosen: {result['level']}\n")

scores = []
for i, q in enumerate(result["questions"], start=1):
    print(f"\nQ{i}. {q}")
    answer = input("Your answer: ")
    g = grade_answer(q, answer)
    scores.append(float(g["score"]))
    print(f"Score: {g['score']}/10")
    print("✅ Good:", g["good"])
    print("❌ Missing:", g["missing"])
    print("💡 Model answer:", g["model_answer"])

print(f"\n🏁 Average score: {sum(scores) / len(scores):.1f}/10")