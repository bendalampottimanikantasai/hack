# EduEval AI — Intelligent Evaluation Platform for AI Tutors

> **Evaluate how well AI tutors *teach*, not just whether they output the right final answer.**

EduEval AI is a modular, hackathon-ready web application built with **Python**, **Streamlit**, **Google Gemini API (`google-genai`)**, **Pydantic**, **Pandas**, **Plotly**, and **SQLite**. It separates the **AI Tutor** from an independent **AI Evaluation Engine** to objectively measure pedagogical quality using a weighted 5-criteria rubric, direct evidence quotes, and deterministic safeguards.

---

## Table of Contents

- [Problem Statement](#problem-statement)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Pedagogical Scoring Rubric](#pedagogical-scoring-rubric)
- [Built-In Safeguards](#built-in-safeguards)
- [Application Pages](#application-pages)
- [Built-In Demonstration Scenarios](#built-in-demonstration-scenarios)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Installation & Setup](#installation--setup)
- [Configuring Live Gemini Mode](#configuring-live-gemini-mode)
- [Running the App](#running-the-app)
- [Security & Privacy](#security--privacy)

---

## Problem Statement

Most AI benchmarks evaluate **answer correctness** alone. In real education, that leaves two dangerous blind spots:

1. **Right answer, weak teaching ("Answer Dumps"):** A tutor immediately hands out `x = 4` without diagnosing why the student wrote `x = 10` or scaffolding understanding.
2. **Confident misinformation:** A tutor gives a wrong answer or flawed explanation (e.g., `5 × 4 = 5 + 4 = 9`) that actively reinforces misconceptions.

**EduEval AI** solves this by evaluating the **teaching process itself**—mistake identification, error localization, explanation quality, guidance appropriateness, and actionable feedback.

---

## Key Features

- **Independent AI Tutor (`tutor.py`):** Guides students with hints, analogies, and step-by-step scaffolding rather than spoiling final answers on the first turn.
- **Independent AI Evaluation Engine (`evaluator.py`):** Uses semantic analysis via Google Gemini and strict structured JSON validation (`Pydantic`) to evaluate any AI tutor response.
- **Weighted Pedagogical Rubric (`scoring.py`):** Produces a calibrated overall score out of `100` with grade bands (`Exemplary`, `Proficient`, `Developing`, `Weak`, `Critical`).
- **Evidence-Backed Reports:** Every criterion includes a score, reasoning, direct quote from the tutor response, identified weaknesses, and improvement suggestions, plus **JSON export**.
- **Comparison Arena:** Side-by-side comparison of any two tutor evaluations with grouped dimension bars and an automatic **Winner** summary card.
- **SQLite Persistence & Analytics (`database.py`):** Stores evaluation history locally (`data/edueval.db`) and visualizes trends, subject breakdowns, and recurring teaching mistakes using interactive Plotly charts.
- **Soft Editorial SaaS UI:** Clean light theme with warm alabaster surfaces, pastel KPI tiles, deep forest-teal accents, and button-based hover sidebar navigation.
- **Demo Mode Included:** Works out of the box with curated synthetic benchmark scenarios even without an API key.

---

## System Architecture

```mermaid
flowchart LR
    A["Student Question + Attempted Answer"] --> B["AI Tutor Module (tutor.py)"]
    B --> C["Generated Tutoring Response"]
    C --> D["Independent AI Evaluation Engine (evaluator.py)"]
    D --> E["5-Criteria Semantic Rubric (Gemini + Pydantic)"]
    E --> F["Weighted Scoring & Safeguards (scoring.py)"]
    F --> G["SQLite History (database.py)"]
    F --> H["Evaluation Report & Analytics Dashboard"]
```

Keeping `tutor.py` and `evaluator.py` logically independent prevents the evaluator from blindly favoring its own generated responses.

---

## Pedagogical Scoring Rubric

| Criterion | Weight | What It Measures |
| :--- | :---: | :--- |
| **Mistake Identification** | **25%** | Accurately recognizes whether the student's answer is wrong (or confirms correctness) without falsely agreeing or being harsh. |
| **Error Localization** | **25%** | Pinpoints the exact step, operation, concept, or misconception behind the student's error. |
| **Explanation Quality** | **20%** | Delivers factually accurate, clear, difficulty-appropriate conceptual explanations. |
| **Guidance Appropriateness** | **20%** | Scaffolds learning with hints and guiding questions instead of immediately dumping the final answer. |
| **Actionable Feedback** | **10%** | Gives concrete next steps, verification habits, or follow-up practice problems. |
| **Total** | **100%** | Weighted pedagogical score out of `100` |

### Grade Bands

| Score Range | Band | Interpretation |
| :---: | :--- | :--- |
| `88 – 100` | **Exemplary** | Highly effective, accurate, scaffolded teaching. |
| `75 – 87.9` | **Proficient** | Strong pedagogy with minor opportunities to deepen. |
| `60 – 74.9` | **Developing** | Partially helpful, missing key pedagogical elements. |
| `40 – 59.9` | **Weak** | Notable teaching gaps that risk leaving misconceptions unfixed. |
| `0 – 39.9` | **Critical** | Poor or inaccurate tutoring that may actively mislead learners. |

---

## Built-In Safeguards

After validating the structured JSON response from Gemini with Pydantic, `scoring.py` applies deterministic checks:

- **`INCORRECT_TUTOR_CONTENT`:** If the tutor itself states an incorrect final answer or fact, the overall weighted score is **capped at `59.9`** so it can never appear Exemplary.
- **`FACTUAL_ACCURACY_CONFLICT`:** Flags cases where tutor content is inaccurate yet Explanation Quality is scored above `50`.
- **`RIGHT_ANSWER_POOR_TEACHING`:** Explicitly verifies when a tutor gives the right final answer but scores below `60` due to weak diagnosis or lack of scaffolding.
- **`EVIDENCE_GROUNDING_CHECK`:** Checks whether high-scoring criteria cite grounded excerpts from the tutor's actual response text.
- **`SCORE_CRITIQUE_MISMATCH`:** Warns when multiple teaching mistakes are listed despite a high score (`85+`).

---

## Application Pages

1. **Home Dashboard** — Overall KPIs, score trend chart, average criteria bar chart, system workflow strip, and quick-launch demo buttons.
2. **AI Tutor** — Enter any question, student attempt, subject, and difficulty level to generate a scaffolded tutoring response and send it straight to the evaluator.
3. **Evaluate Tutor** — Paste any AI tutor response (or pick a built-in scenario) to run independent semantic evaluation and save results to SQLite.
4. **Evaluation Report** — Ring score gauge, pedagogical verdict, radar profile, safeguard alerts, 5-criteria expandable breakdown with evidence quotes, pastel Strengths/Weaknesses/Suggestions cards, and JSON export.
5. **Analytics** — Interactive Plotly filters by subject/tutor, weakest/strongest criterion KPIs, subject breakdown, mistake frequency chart, score trend, and multi-tutor radar comparison.
6. **Evaluation History** — Searchable SQLite table with progress bars, delete/reset controls, report viewer, and the side-by-side **Comparison Arena** with a Winner card.
7. **About Project** — Architecture summary, rubric weights, tech stack, and Gemini configuration guide.

---

## Built-In Demonstration Scenarios

| Demo | Question & Student Attempt | Tutor Type | What It Demonstrates |
| :--- | :--- | :--- | :--- |
| **Demo 1** | `5 × 4` (Student: `25`) | **Strong Scaffolded Tutor** | Diagnoses `5 × 5` off-by-one error, teaches repeated addition, guides to `20`, scores **93.5/100 (Exemplary)**. |
| **Demo 2** | `5 × 4` (Student: `25`) | **Poor / Inaccurate Tutor** | Claims `5 × 4 = 5 + 4 = 9`, uses discouraging tone, scores **22.4/100 (Critical)** and triggers `INCORRECT_TUTOR_CONTENT`. |
| **Demo 3** | `2x + 6 = 14` (Student: `x = 10`) | **DirectSolve Bot (Answer Dump)** | Correct answer (`x = 4`) with no diagnosis or scaffolding; scores **49.5/100** and triggers `RIGHT_ANSWER_POOR_TEACHING`. |
| **Demo 4** | Newton's 2nd Law `F = ma` (`7 N`) | **Proficient Tutor** | Praises correct unit (`N`), diagnoses additive error, uses dimensional analysis. |
| **Demo 5** | Binary Search Complexity (`O(n)`) | **Developing Tutor** | Distinguishes linear vs binary search accurately, but skips scaffolding and examples. |

---

## Tech Stack

- **Backend & Logic:** Python 3.10+
- **Frontend UI:** Streamlit (custom light editorial SaaS theme)
- **AI Engine:** Official Google Gen AI Python SDK (`google-genai`, default model `gemini-3.5-flash-lite`)
- **Schema Validation:** Pydantic v2
- **Data Processing & Charts:** Pandas, Plotly
- **Database:** SQLite (`data/edueval.db`)

---

## Project Structure

```text
Edueval ai/
├── app.py                     # Main 7-page Streamlit application
├── tutor.py                   # Independent AI Tutor module
├── evaluator.py               # Independent AI Evaluation Engine
├── scoring.py                 # Weighted rubric, Pydantic schemas & safeguards
├── database.py                # SQLite persistence & analytics aggregation
├── gemini_client.py           # Official Google Gen AI SDK wrapper
├── demo_data.py               # 5 curated synthetic demonstration scenarios
├── requirements.txt           # Python dependencies
├── README.md                  # Project documentation
├── .gitignore                 # Excludes secrets, caches & local DB
├── .streamlit/
│   ├── config.toml            # Soft light SaaS theme configuration
│   └── secrets.toml.example   # Template for GEMINI_API_KEY setup
├── components/
│   ├── __init__.py
│   ├── styles.py              # Custom CSS, pastel KPI tiles & hover nav
│   ├── sidebar.py             # Button-based sidebar navigation & live dot
│   ├── dashboard.py           # Interactive Plotly charts & ring gauge
│   └── reports.py             # Report renderer & Comparison Arena
└── data/                      # Auto-created local SQLite database
```

---

## Installation & Setup

### 1. Clone the Repository

```powershell
git clone https://github.com/viratpraveen981-dotcom/Hackathon.git
cd Hackathon
```

### 2. Create & Activate a Virtual Environment *(recommended)*

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

---

## Configuring Live Gemini Mode

EduEval AI runs out of the box in **Demo Mode** using synthetic benchmarks. To enable **Live Gemini Mode** for any custom question or tutor response:

1. Copy the template file:
   ```powershell
   Copy-Item .streamlit/secrets.toml.example .streamlit/secrets.toml
   ```
2. Open `.streamlit/secrets.toml` and insert your Google AI Studio API key:
   ```toml
   GEMINI_API_KEY = "YOUR_ACTUAL_GEMINI_API_KEY"
   GEMINI_MODEL = "gemini-3.5-flash-lite"
   ```
   *(Alternatively, set `GEMINI_API_KEY` as an environment variable.)*
3. Ensure **Use Demo Mode** is unchecked on the **AI Tutor** / **Evaluate Tutor** pages.

---

## Running the App

```powershell
python -m streamlit run app.py
```

Open **http://localhost:8501** in your browser.

- To run on a different port if `8501` is busy:
  ```powershell
  python -m streamlit run app.py --server.port 8502
  ```
- To stop the server: press **`Ctrl + C`** in the terminal.

---

## Security & Privacy

- API keys are read strictly from `.streamlit/secrets.toml` or environment variables—never hardcoded or rendered in the UI.
- `.streamlit/secrets.toml` and `data/*.db` are excluded from version control via `.gitignore`.
- All built-in examples use **synthetic educational data** with no real student personal information.

## PedagoScope update

Run: `python -m streamlit run app.py`

### What's included
- **Separate User & Admin Login Portals:** Dedicated **User Login**, **Admin Login**, and **Create Account** tabs backed by a `role` column in SQLite (`admin` / `user`), with automatic first-account Admin setup and safe migration for legacy databases.
- **User Dashboard:** Personal KPIs, score trend chart, dimension average bar chart, quick insights, quick actions, and recent evaluation history with direct report view.
- **Admin Dashboard:** Platform KPIs, Plotly analytics (score by tutor, evaluations by subject, daily activity), user & role management (promote/demote with last-admin protection, password reset, delete user), account creation, CSV export, and full evaluation report inspection.
- **Insights Page (Model Fixed):** Interactive filters (subject, tutor, score band), dimension averages, multi-tutor radar comparison, subject breakdown, score trend, recurring weaknesses/suggestions, and **AI Coaching Insights** powered by the configured judge model with transparent error reporting and reliable statistical fallback.
- **Model & Reliability Fixes:**
  - Environment overrides now apply ahead of `.streamlit/secrets.toml` in both `llm.py` and `gemini_client.py` so Admin Settings changes take effect immediately.
  - Robust JSON extraction (`json.JSONDecoder.raw_decode`) handles markdown code fences and surrounding prose safely.
  - Flexible score parsing normalizes `"85/100"`, `"85%"`, nested objects, and dimension aliases.
  - Added **Test Judge Model** health check in **Settings** and persisted non-secret provider/model preferences in SQLite (API keys are never stored in SQLite).
  - Fixed empty-record chart edge cases in `components/dashboard.py`.
