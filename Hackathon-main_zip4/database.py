"""SQLite persistence layer for EduEval AI evaluation history and analytics."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from demo_data import DEMO_SCENARIOS
from scoring import CRITERIA_CONFIG, EvaluationPayload, build_final_evaluation_record

DB_DIR = Path(__file__).resolve().parent / "data"
DB_PATH = DB_DIR / "edueval.db"


def _connect() -> sqlite3.Connection:
    DB_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create the evaluations table if it does not already exist."""
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS evaluations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                demo_key TEXT UNIQUE,
                created_at TEXT NOT NULL,
                subject TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                tutor_label TEXT NOT NULL,
                evaluation_mode TEXT NOT NULL,
                model_name TEXT NOT NULL,
                question TEXT NOT NULL,
                student_answer TEXT NOT NULL,
                tutor_response TEXT NOT NULL,
                reference_answer TEXT NOT NULL,
                student_answer_correct INTEGER NOT NULL,
                tutor_answer_correct INTEGER NOT NULL,
                weighted_score REAL NOT NULL,
                grade_label TEXT NOT NULL,
                grade_color TEXT NOT NULL,
                mistake_identification_score REAL NOT NULL,
                error_localization_score REAL NOT NULL,
                explanation_quality_score REAL NOT NULL,
                guidance_appropriateness_score REAL NOT NULL,
                actionable_feedback_score REAL NOT NULL,
                result_json TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_evaluation(
    record: Dict[str, object],
    *,
    created_at: Optional[str] = None,
    demo_key: Optional[str] = None,
) -> int:
    """Insert a validated evaluation record into SQLite and return its row ID."""
    init_db()
    ts = created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    criteria = record["criteria"]  # type: ignore[index]

    with _connect() as conn:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO evaluations (
                demo_key, created_at, subject, difficulty, tutor_label,
                evaluation_mode, model_name, question, student_answer,
                tutor_response, reference_answer, student_answer_correct,
                tutor_answer_correct, weighted_score, grade_label, grade_color,
                mistake_identification_score, error_localization_score,
                explanation_quality_score, guidance_appropriateness_score,
                actionable_feedback_score, result_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                demo_key,
                ts,
                str(record["subject"]),
                str(record["difficulty"]),
                str(record["tutor_label"]),
                str(record["evaluation_mode"]),
                str(record["model_name"]),
                str(record["question"]),
                str(record["student_answer"]),
                str(record["tutor_response"]),
                str(record["reference_answer"]),
                1 if record["student_answer_correct"] else 0,
                1 if record["tutor_answer_correct"] else 0,
                float(record["weighted_score"]),
                str(record["grade_label"]),
                str(record["grade_color"]),
                float(criteria["mistake_identification"]["score"]),
                float(criteria["error_localization"]["score"]),
                float(criteria["explanation_quality"]["score"]),
                float(criteria["guidance_appropriateness"]["score"]),
                float(criteria["actionable_feedback"]["score"]),
                json.dumps(record),
            ),
        )
        conn.commit()
        if cursor.lastrowid:
            return int(cursor.lastrowid)
        # If demo_key already existed, fetch its existing id
        if demo_key:
            row = conn.execute(
                "SELECT id FROM evaluations WHERE demo_key = ?", (demo_key,)
            ).fetchone()
            if row:
                return int(row["id"])
        return -1


def seed_demo_data() -> int:
    """Seed the database with built-in synthetic demo evaluations if empty."""
    init_db()
    with _connect() as conn:
        count = conn.execute("SELECT COUNT(*) AS c FROM evaluations").fetchone()["c"]
        if count > 0:
            return 0

    inserted = 0
    for scenario in DEMO_SCENARIOS:
        payload = EvaluationPayload.model_validate(scenario["evaluation"])
        record = build_final_evaluation_record(
            question=str(scenario["question"]),
            student_answer=str(scenario["student_answer"]),
            tutor_response=str(scenario["tutor_response"]),
            subject=str(scenario["subject"]),
            difficulty=str(scenario["difficulty"]),
            tutor_label=str(scenario["tutor_label"]),
            evaluation_mode="Demo Mode (Curated Synthetic)",
            model_name="synthetic-demo",
            payload=payload,
        )
        save_evaluation(
            record,
            created_at=str(scenario["created_at"]),
            demo_key=str(scenario["id"]),
        )
        inserted += 1
    return inserted


def _row_to_dict(row: sqlite3.Row) -> Dict[str, object]:
    data = json.loads(row["result_json"])
    data["id"] = int(row["id"])
    data["created_at"] = str(row["created_at"])
    data["demo_key"] = row["demo_key"]
    return data


def get_all_evaluations(limit: Optional[int] = None) -> List[Dict[str, object]]:
    """Retrieve stored evaluations ordered newest first."""
    init_db()
    query = "SELECT * FROM evaluations ORDER BY created_at DESC, id DESC"
    params: tuple = ()
    if limit is not None:
        query += " LIMIT ?"
        params = (int(limit),)
    with _connect() as conn:
        rows = conn.execute(query, params).fetchall()
    return [_row_to_dict(r) for r in rows]


def get_evaluation_by_id(eval_id: int) -> Optional[Dict[str, object]]:
    """Retrieve a single evaluation record by its ID."""
    init_db()
    with _connect() as conn:
        row = conn.execute("SELECT * FROM evaluations WHERE id = ?", (int(eval_id),)).fetchone()
    return _row_to_dict(row) if row else None


def delete_evaluation(eval_id: int) -> bool:
    """Delete an evaluation record by ID."""
    init_db()
    with _connect() as conn:
        cursor = conn.execute("DELETE FROM evaluations WHERE id = ?", (int(eval_id),))
        conn.commit()
    return cursor.rowcount > 0


def reset_demo_data() -> int:
    """Clear all rows and reload the built-in synthetic demo evaluations."""
    init_db()
    with _connect() as conn:
        conn.execute("DELETE FROM evaluations")
        conn.commit()
    return seed_demo_data()


def get_analytics_summary(records: Optional[List[Dict[str, object]]] = None) -> Dict[str, object]:
    """Compute aggregate metrics across evaluation records."""
    if records is None:
        records = get_all_evaluations()
    if not records:
        return {
            "total": 0,
            "avg_score": 0.0,
            "best_score": 0.0,
            "lowest_score": 0.0,
            "tutor_accuracy_pct": 0.0,
            "safeguard_alerts": 0,
            "criteria_avgs": {k: 0.0 for k in CRITERIA_CONFIG},
            "mistake_counts": {},
        }

    total = len(records)
    scores = [float(r["weighted_score"]) for r in records]
    correct_tutors = sum(1 for r in records if r.get("tutor_answer_correct"))
    safeguard_alerts = sum(len(r.get("safeguard_flags", [])) for r in records)

    criteria_avgs: Dict[str, float] = {}
    for key in CRITERIA_CONFIG:
        vals = [float(r["criteria"][key]["score"]) for r in records]  # type: ignore[index]
        criteria_avgs[key] = round(sum(vals) / total, 1)

    mistake_counts: Dict[str, int] = {}
    for r in records:
        for mistake in r.get("teaching_mistakes", []):  # type: ignore[union-attr]
            m = str(mistake).strip()
            if m:
                mistake_counts[m] = mistake_counts.get(m, 0) + 1

    return {
        "total": total,
        "avg_score": round(sum(scores) / total, 1),
        "best_score": round(max(scores), 1),
        "lowest_score": round(min(scores), 1),
        "tutor_accuracy_pct": round((correct_tutors / total) * 100, 1),
        "safeguard_alerts": safeguard_alerts,
        "criteria_avgs": criteria_avgs,
        "mistake_counts": mistake_counts,
    }
