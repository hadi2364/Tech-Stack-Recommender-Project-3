# 🧠 Tech Stack Recommender

> **Find your perfect tech career path — powered by TF-IDF and cosine similarity.**

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.x-orange?logo=scikit-learn&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-2.x-150458?logo=pandas&logoColor=white)
![rich](https://img.shields.io/badge/rich-terminal%20UI-green)

---

## What is this?

Tech Stack Recommender is a **content-based AI recommendation engine** that takes your current skills as input and returns the top-matching tech career paths — ranked by relevance, displayed in a clean, colourful terminal UI.

No sign-up. No API keys. No internet required. Just your skills and instant results.

---

## How it works

This project uses **content-based filtering** — it matches *your* skills against *role* skill profiles using text similarity math, not user behaviour data (that would be collaborative filtering).

### The pipeline

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   Input Skills          Vectorize            Score             │
│  ┌──────────┐         ┌──────────┐        ┌──────────┐         │
│  │ Python   │──────▶  │  TF-IDF  │──────▶ │  Cosine  │         │
│  │ Docker   │         │Vectorizer│        │Similarity│         │
│  │ SQL ...  │         └──────────┘        └────┬─────┘         │
│  └──────────┘                                  │               │
│                                                ▼               │
│                                          ┌──────────┐          │
│                                          │   Sort   │          │
│                                          │(desc %)  │          │
│                                          └────┬─────┘          │
│                                               │                │
│                                               ▼                │
│                                         ┌──────────┐           │
│                                         │  Filter  │           │
│                                         │  Top N   │           │
│                                         └────┬─────┘           │
│                                              │                 │
│                                              ▼                 │
│                                       ┌────────────┐           │
│                                       │   Output   │           │
│                                       │ Rich Table │           │
│                                       └────────────┘           │
└─────────────────────────────────────────────────────────────────┘
```

### Step-by-step explanation

1. **TF-IDF Vectorization** — Each role's skill list and your input are converted into numeric vectors. TF-IDF (Term Frequency–Inverse Document Frequency) weights each skill by how distinctive it is across all roles. Common skills get lower weight; rare, specific skills get higher weight.

2. **Cosine Similarity** — The angle between your skill vector and each role vector is measured. A score of `1.0` means a perfect match; `0.0` means no overlap at all. This is scale-invariant — it doesn't matter if one role lists 5 skills and another lists 10.

3. **Ranking & Filtering** — Roles are sorted by descending similarity score, and the top N are returned with a human-readable `match_percent`.

---

## Installation

```bash
# 1. Clone the repo
git clone https://github.com/your-username/tech-stack-recommender.git
cd tech-stack-recommender

# 2. (Optional but recommended) create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Usage

### CLI mode (recommended)

Pass your skills directly as arguments:

```bash
python app.py --skills Python "Machine Learning" SQL Pandas Statistics
```

Control how many results to show with `--top`:

```bash
python app.py --skills Docker Kubernetes Terraform Linux CI/CD --top 5
```

### Interactive mode

Run without arguments and the app will prompt you:

```bash
python app.py
```

```
Enter your skills (comma-separated, at least 3):
  > JavaScript, React, Node.js, SQL, TypeScript
```

---

## Sample output

```
╔══════════════════════════════════════════════════════╗
║                                                      ║
║    Tech Stack Recommender                            ║
║    Content-based career path matching ·              ║
║    powered by TF-IDF & Cosine Similarity             ║
║                                                      ║
╚══════════════════════════════════════════════════════╝

Analysing 5 skill(s): Python, Machine Learning, SQL, Pandas, Statistics

╭─────────────────────────────────────────────────────────────────────╮
│                   Your Top Career Path Matches                      │
├────┬──────────────────────┬──────────────────────────┬─────────────┤
│  # │ Role                 │ Key Skills               │ Match       │
├────┼──────────────────────┼──────────────────────────┼─────────────┤
│  1 │ Data Scientist       │ Python, Machine Learning,│ ████████░░  │
│    │                      │ Statistics, Pandas, NumPy│   78.4%     │
├────┼──────────────────────┼──────────────────────────┼─────────────┤
│  2 │ Data Analyst         │ SQL, Excel, Power BI,    │ █████░░░░░  │
│    │                      │ Tableau, Python…         │   51.2%     │
├────┼──────────────────────┼──────────────────────────┼─────────────┤
│  3 │ ML Engineer          │ Python, TensorFlow,      │ ████░░░░░░  │
│    │                      │ PyTorch, Deep Learning…  │   43.7%     │
╰────┴──────────────────────┴──────────────────────────┴─────────────╯
```

---

## Cold-start handling

If none of your input skills appear anywhere in the dataset vocabulary, all cosine similarity scores will be `0.0` — this is the **cold-start problem**.

Instead of returning an empty or misleading result, the recommender falls back to ranking roles by the number of skills they cover (a proxy for "most popular / broadest role") and displays a clear warning:

```
┌─────────────────────────────────────────────────────┐
│ ⚠  Cold-start detected!                             │
│ None of your skills matched our dataset vocabulary. │
│ Showing the most skill-rich roles as a starting     │
│ point instead.                                      │
└─────────────────────────────────────────────────────┘
```

---

## Project structure

```
tech-stack-recommender/
├── data/
│   └── raw_skills.csv        # 10 roles × 5–7 skills each
├── recommender/
│   ├── __init__.py
│   ├── engine.py             # TF-IDF + cosine similarity logic
│   └── display.py            # Rich terminal UI
├── app.py                    # CLI entry point (argparse + interactive)
├── requirements.txt
├── README.md
└── .gitignore
```

---

## Tech stack

| Tool | Purpose |
|---|---|
| `pandas` | Dataset loading and result DataFrame manipulation |
| `scikit-learn` | TF-IDF vectorization and cosine similarity |
| `rich` | Colourful, formatted terminal output |

---

## Future improvements

- **Streamlit web UI** — wrap the engine in a simple web interface so non-technical users can interact with it in a browser.
- **Weighted skill proficiency** — let users rate each skill (beginner / intermediate / expert) and factor that weight into the TF-IDF score.
- **Collaborative filtering layer** — once user interaction data is available, blend content-based scores with "users like you also matched…" signals.
- **Larger dataset** — expand beyond 10 roles; pull from real job-posting APIs (LinkedIn, Indeed) to keep skill profiles current.
- **Skill gap report** — after showing the top match, list which skills from that role the user is *missing* as a learning roadmap.

---

## License

MIT — free to use, modify, and share.
