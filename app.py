from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from agents.resume_agent import read_document
from agents.interviewer_agent import grade_answer
from coordinator import prep_app

st.set_page_config(page_title="Placement Prep Agents", layout="wide")

HERE = Path(__file__).parent


# ---------- Look and feel ----------
def load_style():
    css = (HERE / "style.css").read_text()
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def pond_background():
    """Pond photo behind the whole app, with a ripple wherever you click (WebGL)."""
    if not (HERE / "static" / "pond.jpg").exists():
        st.warning("Add a photo at static/pond.jpg to see the pond background.")
        return

    # Photo on Streamlit's outer box; inner boxes see-through so it shows
    st.markdown("""<style>
      .stApp { background: url(app/static/pond.jpg) center / cover no-repeat !important; }
      [data-testid="stAppViewContainer"], [data-testid="stMain"],
      [data-testid="stHeader"], [data-testid="stBottomBlockContainer"] {
        background: transparent !important;
      }
    </style>""", unsafe_allow_html=True)

    # Ripples run on that same box: the library puts its canvas BEHIND the box's content
    components.html("""
<script>
  const win = window.parent;
  const doc = win.document;
  if (!win.__pondStarted) {
    win.__pondStarted = true;
    function load(src, done) {
      const s = doc.createElement("script");
      s.src = src;
      s.onload = done;
      doc.head.appendChild(s);
    }
    load("https://cdn.jsdelivr.net/npm/jquery@3.7.1/dist/jquery.min.js", function () {
      load("https://cdn.jsdelivr.net/npm/jquery.ripples@0.6.3/dist/jquery.ripples.min.js", function () {
        setTimeout(function () {
          try {
            const $app = win.jQuery(".stApp");
            $app.ripples({ resolution: 512, dropRadius: 22, perturbance: 0.04, interactive: false });
            doc.addEventListener("click", function (e) {
              $app.ripples("drop", e.clientX, e.clientY, 24, 0.06);
            });
            setInterval(function () {
              $app.ripples("drop", Math.random() * win.innerWidth,
                           Math.random() * win.innerHeight, 18, 0.02);
            }, 2500);
          } catch (e) {
            console.log("Pond ripples disabled:", e);
          }
        }, 800);
      });
    });
  }
</script>
""", height=0)


def hero_text():
    st.markdown("""
<div class="hero">
  <div class="hero-nav"><span class="logo">PREP</span><span class="tag">3 AI agents</span></div>
  <div class="label">AI INTERVIEW COACH</div>
  <h1 class="headline">Let the agents<br><em>prepare you.</em></h1>
  <p class="sub">Company research, resume gap analysis and a graded mock interview,
  built around the job you want.</p>
</div>
""", unsafe_allow_html=True)


load_style()
pond_background()
hero_text()


# ---------- Agent progress labels ----------
from html import escape as esc


def score_tone(score):
    if score >= 7:
        return "good"
    if score >= 4:
        return "okay"
    return "low"


def feedback_card(n, h):
    """One answered (or skipped) question, as a readable card."""
    q = esc(h["q"])
    if h.get("skipped"):
        return f"""
<div class="fb-card fb-skipped">
  <div class="fb-top"><span class="q-number">Question {n}</span><span class="fb-pill fb-pill-skip">Skipped</span></div>
  <div class="fb-q">{q}</div>
</div>"""
    g = h["g"]
    score = float(g["score"])
    return f"""
<div class="fb-card">
  <div class="fb-top">
    <span class="q-number">Question {n}</span>
    <span class="fb-pill fb-pill-{score_tone(score)}">{score:g} / 10</span>
  </div>
  <div class="fb-q">{q}</div>
  <div class="fb-label">You said</div>
  <div class="fb-answer">{esc(h["a"])}</div>
  <div class="fb-grid">
    <div class="fb-note fb-note-good"><div class="fb-label">What worked</div>{esc(str(g["good"]))}</div>
    <div class="fb-note fb-note-miss"><div class="fb-label">What to add</div>{esc(str(g["missing"]))}</div>
  </div>
  <div class="fb-label">A stronger answer</div>
  <div class="fb-model">{esc(str(g["model_answer"]))}</div>
</div>"""


NODE_LABELS = {
    "research": "Research agent searched the web and wrote a company brief",
    "resume": "Resume agent compared your resume with the JD",
    "basic_questions": "Interviewer agent prepared basic questions (low match score)",
    "advanced_questions": "Interviewer agent prepared advanced questions (high match score)",
}

# ---------- Sidebar: inputs ----------
with st.sidebar:
    st.header("Your details")
    company = st.text_input("Company name", placeholder="e.g. Infosys")
    resume_file = st.file_uploader("Your resume (PDF or DOCX)", type=["pdf", "docx", "doc"])
    jd_file = st.file_uploader("Job description (PDF or DOCX)", type=["pdf", "docx", "doc"])
    num_q = st.slider("Number of questions", 3, 10, 5)
    ready = bool(company.strip()) and resume_file is not None and jd_file is not None
    if not ready:
        st.caption("Fill in all three: company, resume and JD, to start.")
    start = st.button("Start", type="primary", use_container_width=True, disabled=not ready)

# ---------- Run the agents ----------
if start:
    if not (company.strip() and resume_file and jd_file):
        st.sidebar.error("Please fill in the company and upload both files.")
        st.stop()
    try:
        inputs = {
            "company": company,
            "resume_text": read_document(resume_file),
            "jd_text": read_document(jd_file),
            "num_questions": num_q,
        }
    except ValueError as e:
        st.sidebar.error(str(e))
        st.stop()

    result = dict(inputs)
    with st.status("Agents working...", expanded=True) as status:
        for update in prep_app.stream(inputs, stream_mode="updates"):
            for node, data in update.items():
                st.write(NODE_LABELS.get(node, node))
                result.update(data)
        status.update(label="All agents finished", state="complete", expanded=False)

    st.session_state.result = result
    st.session_state.q_index = 0
    st.session_state.history = []

# ---------- Show results ----------
if "result" in st.session_state:
    r = st.session_state.result

    col1, col2 = st.columns(2)
    with col1:
        with st.expander("Company research", expanded=True):
            st.markdown(r["company_brief"])
            if r.get("sources"):
                st.markdown("**Sources:**")
                for s in r["sources"]:
                    st.markdown(f"- [{s['title']}]({s['url']})")
    with col2:
        with st.expander("Resume match", expanded=True):
            a = r["resume_analysis"]
            st.metric("Match score", f"{a['match_score']}/100")
            st.markdown("**Matching skills:** " + ", ".join(a["matching_skills"]))
            st.markdown("**Missing skills:** " + ", ".join(a["missing_skills"]))
            st.markdown("**Advice:**")
            for tip in a["advice"]:
                st.markdown(f"- {tip}")

    st.divider()

    questions = r["questions"]
    history = st.session_state.history
    i = st.session_state.q_index
    total = len(questions)

    # ----- Mock interview header -----
    st.markdown(f"""
<div class="mi-header">
  <div>
    <div class="mi-eyebrow">MOCK INTERVIEW</div>
    <div class="mi-title">Your interview with {esc(r['company'])}</div>
  </div>
  <div class="mi-chip">{esc(r['level']).capitalize()} level</div>
</div>
""", unsafe_allow_html=True)
    st.progress(min(i, total) / total, text=f"{min(i, total)} of {total} questions done")

    # ----- Answered / skipped questions -----
    for n, h in enumerate(history, start=1):
        st.markdown(feedback_card(n, h), unsafe_allow_html=True)

    # ----- Current question -----
    if i < total:
        with st.container(border=True, key="question_box"):
            st.markdown(f"""
<div class="q-number">Question {i + 1} of {total}</div>
<div class="q-text">{esc(questions[i])}</div>
""", unsafe_allow_html=True)
            answer = st.text_area("Your answer", key=f"answer_{i}", height=160,
                                  placeholder="Take your time. Answer as you would in the room.",
                                  label_visibility="collapsed")
            b1, b2, _ = st.columns([1, 1, 4])
            submit = b1.button("Submit answer", key=f"submit_{i}", use_container_width=True)
            skip = b2.button("Skip", key=f"skip_{i}", use_container_width=True)

        if skip:
            history.append({"q": questions[i], "skipped": True})
            st.session_state.q_index += 1
            st.rerun()
        if submit:
            if not answer.strip():
                st.warning("Type an answer first, or press Skip.")
            else:
                with st.spinner("Grading..."):
                    g = grade_answer(questions[i], answer)
                history.append({"q": questions[i], "a": answer, "g": g})
                st.session_state.q_index += 1
                st.rerun()
    else:
        answered = [h for h in history if not h.get("skipped")]
        skipped = [h["q"] for h in history if h.get("skipped")]
        if answered:
            scores = [float(h["g"]["score"]) for h in answered]
            st.success(f"Interview complete. Average score: {sum(scores) / len(scores):.1f}/10 "
                       f"({len(answered)} answered, {len(skipped)} skipped)")
        else:
            st.warning("Interview complete. You skipped every question, so there's no score.")
        weak = [h["q"] for h in answered if float(h["g"]["score"]) < 6] + skipped
        if weak:
            st.markdown("**Revise these topics:**")
            for q in weak:
                st.markdown(f"- {q}")
