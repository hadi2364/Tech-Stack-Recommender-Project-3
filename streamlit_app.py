"""
streamlit_app.py — Professional web UI for the Tech Stack Recommender.
Run with: streamlit run streamlit_app.py
"""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))
from recommender.engine import load_dataset, recommend
from recommender.pdf_report import generate_pdf

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Tech Stack Recommender",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = Path(__file__).parent / "data" / "raw_skills.csv"

ALL_SKILLS = sorted([
    "Python", "Machine Learning", "Statistics", "Data Visualization", "Pandas",
    "NumPy", "SQL", "Docker", "Kubernetes", "CI/CD", "Linux", "Terraform",
    "Ansible", "Bash", "Java", "REST APIs", "Node.js", "PostgreSQL",
    "System Design", "JavaScript", "React", "CSS", "HTML", "TypeScript",
    "Redux", "UI/UX", "AWS", "Azure", "GCP", "Networking", "Security",
    "Cloud Computing", "TensorFlow", "PyTorch", "Deep Learning", "MLOps",
    "Feature Engineering", "Excel", "Power BI", "Tableau", "Penetration Testing",
    "Network Security", "Cryptography", "SIEM", "Compliance", "Swift", "Kotlin",
    "React Native", "Flutter", "iOS", "Android",
])

ROLE_ICONS = {
    "Data Scientist": "📊", "DevOps Engineer": "⚙️", "Backend Developer": "🖥️",
    "Frontend Developer": "🎨", "Cloud Architect": "☁️", "ML Engineer": "🤖",
    "Data Analyst": "📈", "Security Engineer": "🔒",
    "Full Stack Developer": "🌐", "Mobile Developer": "📱",
}

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.stApp { background: linear-gradient(135deg, #0f0c29, #302b63, #24243e); min-height: 100vh; }

.hero { text-align:center; padding:3rem 1rem 2rem; }
.hero h1 {
    font-size:3rem; font-weight:700;
    background:linear-gradient(90deg,#a78bfa,#60a5fa,#34d399);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; margin-bottom:0.4rem;
}
.hero p { color:#94a3b8; font-size:1.1rem; margin-top:0; }

[data-testid="stSidebar"] {
    background:rgba(15,12,41,0.85) !important;
    border-right:1px solid rgba(167,139,250,0.2);
}
[data-testid="stSidebar"] * { color:#e2e8f0 !important; }

.result-card {
    background:rgba(255,255,255,0.05); border:1px solid rgba(167,139,250,0.25);
    border-radius:16px; padding:1.5rem 1.8rem; margin-bottom:1.2rem;
    backdrop-filter:blur(10px); transition:transform 0.2s ease,border-color 0.2s ease;
}
.result-card:hover { transform:translateY(-3px); border-color:rgba(167,139,250,0.6); }
.card-rank {
    font-size:0.8rem; font-weight:600; color:#a78bfa;
    background:rgba(167,139,250,0.15); padding:2px 10px;
    border-radius:20px; letter-spacing:0.05em;
}
.card-title { font-size:1.3rem; font-weight:700; color:#f1f5f9; margin:0.4rem 0 0.8rem; }
.match-label {
    font-size:0.78rem; color:#94a3b8; margin-bottom:4px;
    font-weight:500; letter-spacing:0.06em; text-transform:uppercase;
}
.progress-track {
    background:rgba(255,255,255,0.08); border-radius:999px;
    height:10px; width:100%; overflow:hidden; margin-bottom:6px;
}
.progress-fill { height:100%; border-radius:999px; }
.match-pct { font-size:1.6rem; font-weight:700; margin-bottom:1rem; }
.skill-tag {
    display:inline-block; background:rgba(96,165,250,0.15); color:#93c5fd;
    border:1px solid rgba(96,165,250,0.3); border-radius:20px;
    padding:3px 12px; font-size:0.78rem; font-weight:500; margin:3px 3px 3px 0;
}
.skill-tag.matched {
    background:rgba(52,211,153,0.15); color:#6ee7b7; border-color:rgba(52,211,153,0.35);
}
.cold-start-box {
    background:rgba(251,191,36,0.1); border:1px solid rgba(251,191,36,0.4);
    border-radius:12px; padding:1rem 1.4rem; margin-bottom:1.5rem; color:#fde68a;
}
.stats-row { display:flex; gap:1rem; margin-bottom:2rem; flex-wrap:wrap; }
.stat-chip {
    background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.12);
    border-radius:12px; padding:0.6rem 1.2rem; color:#cbd5e1; font-size:0.85rem; font-weight:500;
}
.stat-chip span { color:#a78bfa; font-weight:700; }
.divider { border:none; border-top:1px solid rgba(255,255,255,0.08); margin:1.5rem 0; }

.pdf-section {
    background:rgba(255,255,255,0.04); border:1px solid rgba(96,165,250,0.25);
    border-radius:16px; padding:2rem; margin-top:2rem;
}
.pdf-title { font-size:1.2rem; font-weight:700; color:#f1f5f9; margin-bottom:0.3rem; }
.pdf-sub { font-size:0.88rem; color:#94a3b8; margin-bottom:0; }

.how-step { display:flex; align-items:flex-start; gap:1rem; margin-bottom:1rem; }
.step-num {
    background:linear-gradient(135deg,#a78bfa,#60a5fa); color:white;
    border-radius:50%; width:28px; height:28px; display:flex;
    align-items:center; justify-content:center; font-size:0.8rem; font-weight:700; flex-shrink:0;
}
.step-text { color:#cbd5e1; font-size:0.9rem; padding-top:4px; }

.stButton > button {
    background:linear-gradient(135deg,#a78bfa,#60a5fa) !important;
    color:white !important; border:none !important; border-radius:10px !important;
    font-weight:600 !important; font-size:1rem !important;
    padding:0.6rem 2rem !important; width:100%; transition:opacity 0.2s ease !important;
}
.stButton > button:hover { opacity:0.88 !important; }
[data-baseweb="tag"] {
    background-color:rgba(167,139,250,0.25) !important;
    border-color:rgba(167,139,250,0.5) !important;
}
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────
def _bar_colour(pct: float) -> str:
    if pct >= 70: return "linear-gradient(90deg,#34d399,#059669)"
    if pct >= 45: return "linear-gradient(90deg,#60a5fa,#3b82f6)"
    if pct >= 20: return "linear-gradient(90deg,#fbbf24,#f59e0b)"
    return "linear-gradient(90deg,#f87171,#ef4444)"

def _pct_colour(pct: float) -> str:
    if pct >= 70: return "#34d399"
    if pct >= 45: return "#60a5fa"
    if pct >= 20: return "#fbbf24"
    return "#f87171"

def _render_card(rank: int, role: str, skills: str, match_pct: float,
                 user_skills: list[str], cold_start: bool) -> None:
    icon = ROLE_ICONS.get(role, "💼")
    user_lower = {s.lower() for s in user_skills}
    skill_tags_html = "".join(
        f'<span class="skill-tag{" matched" if sk.lower() in user_lower else ""}">{sk}</span>'
        for sk in skills.split()
    )
    rank_labels = {1: "BEST MATCH", 2: "STRONG MATCH", 3: "GOOD MATCH"}
    rank_label  = rank_labels.get(rank, f"MATCH #{rank}")

    if cold_start:
        bar_html = '<p style="color:#fde68a;font-size:0.85rem;">Fallback ranking — no vocabulary match</p>'
        pct_html = ""
    else:
        bar_html = f"""
        <div class="match-label">Match Score</div>
        <div class="progress-track">
          <div class="progress-fill" style="width:{match_pct}%;background:{_bar_colour(match_pct)};"></div>
        </div>"""
        pct_html = f'<div class="match-pct" style="color:{_pct_colour(match_pct)};">{match_pct:.1f}%</div>'

    st.markdown(f"""
    <div class="result-card">
      <div class="card-rank">{rank_label}</div>
      <div class="card-title">{icon}&nbsp; {role}</div>
      {pct_html}{bar_html}
      <hr class="divider">
      <div class="match-label">Key Skills</div>
      <div>{skill_tags_html}</div>
      <div style="margin-top:0.6rem;font-size:0.75rem;color:#64748b;">Green = skills you already have</div>
    </div>
    """, unsafe_allow_html=True)


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🧠 Tech Stack Recommender")
    st.markdown("<hr style='border-color:rgba(167,139,250,0.3);'>", unsafe_allow_html=True)

    st.markdown("### Your Skills")
    selected_skills = st.multiselect(
        label="skills", options=ALL_SKILLS,
        placeholder="e.g. Python, Docker, SQL...", label_visibility="collapsed",
    )
    st.markdown("### Custom Skills")
    custom_input = st.text_input(
        "custom", placeholder="e.g. Rust, WebAssembly (comma-separated)",
        label_visibility="collapsed",
    )
    st.markdown("### Results")
    top_n = st.slider("Number of recommendations", min_value=1, max_value=10, value=3)

    st.markdown("<hr style='border-color:rgba(167,139,250,0.3);'>", unsafe_allow_html=True)
    run_btn = st.button("Find My Career Path →")

    st.markdown("<hr style='border-color:rgba(167,139,250,0.3);'>", unsafe_allow_html=True)
    st.markdown("#### How it works")
    st.markdown("""
    <div class="how-step"><div class="step-num">1</div>
      <div class="step-text">Skills converted to a <b>TF-IDF vector</b></div></div>
    <div class="how-step"><div class="step-num">2</div>
      <div class="step-text"><b>Cosine similarity</b> scored vs every role</div></div>
    <div class="how-step"><div class="step-num">3</div>
      <div class="step-text">Roles <b>ranked</b> by match %</div></div>
    <div class="how-step"><div class="step-num">4</div>
      <div class="step-text">Results <b>downloaded</b> as PDF</div></div>
    """, unsafe_allow_html=True)


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>Tech Stack Recommender</h1>
  <p>Discover the tech career paths that match your skills — powered by AI</p>
</div>
""", unsafe_allow_html=True)

# ── Landing state ─────────────────────────────────────────────────────────────
if not run_btn:
    c1, c2, c3 = st.columns(3)
    for col, icon, title, desc in [
        (c1, "🎯", "Skill-Based Matching",
         "Select your skills and get instant career path recommendations"),
        (c2, "📊", "Match Percentages",
         "See how well your skills align with each role using cosine similarity"),
        (c3, "📄", "Download as PDF",
         "Export a beautifully formatted PDF report of your results in one click"),
    ]:
        with col:
            st.markdown(f"""
            <div class="result-card" style="text-align:center;padding:2rem;">
              <div style="font-size:2.5rem;">{icon}</div>
              <div style="color:#f1f5f9;font-weight:600;margin-top:0.5rem;">{title}</div>
              <div style="color:#94a3b8;font-size:0.85rem;margin-top:0.4rem;">{desc}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("""
    <div style="text-align:center;margin-top:3rem;color:#475569;font-size:0.9rem;">
      Select your skills in the sidebar and click
      <b style="color:#a78bfa;">Find My Career Path</b>
    </div>""", unsafe_allow_html=True)
    st.stop()

# ── Validate skills ───────────────────────────────────────────────────────────
custom_skills   = [s.strip() for s in custom_input.split(",") if s.strip()]
all_user_skills = selected_skills + custom_skills

if len(all_user_skills) < 3:
    st.markdown(f"""
    <div class="cold-start-box">
      <b>Not enough skills</b><br>
      Please select or enter at least <b>3 skills</b>.
      You currently have <b>{len(all_user_skills)}</b>.
    </div>""", unsafe_allow_html=True)
    st.stop()

# ── Run engine ────────────────────────────────────────────────────────────────
try:
    df = load_dataset(str(DATA_PATH))
    results, cold_start = recommend(all_user_skills, df, top_n=top_n)
except Exception as e:
    st.error(f"Something went wrong: {e}")
    st.stop()

# ── Stats row ─────────────────────────────────────────────────────────────────
top_match = results.iloc[0]["match_percent"] if not cold_start else 0.0
avg_match = results["match_percent"].mean()   if not cold_start else 0.0

st.markdown(f"""
<div class="stats-row">
  <div class="stat-chip">Skills analysed: <span>{len(all_user_skills)}</span></div>
  <div class="stat-chip">Roles compared: <span>10</span></div>
  <div class="stat-chip">Top match: <span>{top_match:.1f}%</span></div>
  <div class="stat-chip">Avg match: <span>{avg_match:.1f}%</span></div>
  <div class="stat-chip">Results shown: <span>{len(results)}</span></div>
</div>""", unsafe_allow_html=True)

if cold_start:
    st.markdown("""
    <div class="cold-start-box">
      <b>Cold-start fallback</b><br>
      None of your skills matched our dataset vocabulary.
      Showing the most skill-rich roles as a starting point instead.
    </div>""", unsafe_allow_html=True)

# ── Result cards ──────────────────────────────────────────────────────────────
st.markdown(f"### Top {len(results)} Career Path{'s' if len(results) > 1 else ''} for You")
for rank, row in enumerate(results.itertuples(), start=1):
    _render_card(rank, row.role, row.skills, row.match_percent, all_user_skills, cold_start)

# ── PDF download section ──────────────────────────────────────────────────────
st.markdown("""
<div class="pdf-section">
  <div class="pdf-title">📄 Download Your Results as PDF</div>
  <div class="pdf-sub">
    Export a beautifully formatted report with your match scores, skill tags, and career insights.
  </div>
</div>
""", unsafe_allow_html=True)

st.markdown("<div style='margin-top:1.2rem;'></div>", unsafe_allow_html=True)

try:
    pdf_bytes = generate_pdf(all_user_skills, results, cold_start)
    st.download_button(
        label="Download PDF Report",
        data=pdf_bytes,
        file_name="tech_stack_recommendations.pdf",
        mime="application/pdf",
    )
except Exception as e:
    st.error(f"Could not generate PDF: {e}")

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<hr style="border-color:rgba(255,255,255,0.06);margin-top:3rem;">
<div style="text-align:center;color:#334155;font-size:0.8rem;padding-bottom:2rem;">
  Tech Stack Recommender &nbsp;·&nbsp; TF-IDF + Cosine Similarity &nbsp;·&nbsp; Content-based filtering
</div>
""", unsafe_allow_html=True)
