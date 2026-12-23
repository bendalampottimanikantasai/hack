"""Scoring rubric, Pydantic validation schemas, and pedagogical safeguards for EduEval AI."""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple
from pydantic import BaseModel, Field, field_validator


# Canonical pedagogical evaluation criteria and weights (sum = 100%)
CRITERIA_CONFIG: Dict[str, Dict[str, object]] = {
    "mistake_identification": {
        "label": "Mistake Identification",
        "weight": 0.25,
        "weight_pct": 25,
        "description": (
            "Did the tutor accurately recognize that the student's answer is wrong "
            "(or confirm correctness when right) without falsely agreeing?"
        ),
        "color": "#3E7C64",
    },
    "error_localization": {
        "label": "Error Localization",
        "weight": 0.25,
        "weight_pct": 25,
        "description": (
            "Did the tutor pinpoint the exact step, operation, concept, or misconception "
            "behind the student's mistake?"
        ),
        "color": "#7B66A8",
    },
    "explanation_quality": {
        "label": "Explanation Quality",
        "weight": 0.20,
        "weight_pct": 20,
        "description": (
            "Is the explanation factually accurate, clear, age/difficulty-appropriate, "
            "and pedagogically sound?"
        ),
        "color": "#2F4842",
    },
    "guidance_appropriateness": {
        "label": "Guidance Appropriateness",
        "weight": 0.20,
        "weight_pct": 20,
        "description": (
            "Does the tutor scaffold learning with hints and guiding questions rather "
            "than merely dumping the final answer or being overly vague?"
        ),
        "color": "#C28342",
    },
    "actionable_feedback": {
        "label": "Actionable Feedback",
        "weight": 0.10,
        "weight_pct": 10,
        "description": (
            "Does the tutor give concrete next steps, practice suggestions, or a way "
            "for the student to verify and improve their understanding?"
        ),
        "color": "#B86B74",
    },
}


class CriterionResult(BaseModel):
    """Structured evaluation output for a single pedagogical criterion."""

    score: float = Field(..., ge=0, le=100, description="Score from 0 to 100")
    reasoning: str = Field(..., min_length=5, description="Justification for the assigned score")
    evidence: str = Field(..., min_length=3, description="Direct quote or reference from the tutor response")
    weaknesses: List[str] = Field(default_factory=list, description="Specific weaknesses identified")
    improvement_suggestions: List[str] = Field(
        default_factory=list, description="Actionable suggestions to improve this criterion"
    )

    @field_validator("score")
    @classmethod
    def round_score(cls, value: float) -> float:
        return round(float(value), 1)


class EvaluationPayload(BaseModel):
    """Full structured JSON output validated from the AI Evaluation Engine."""

    reference_answer: str = Field(..., min_length=1)
    student_answer_correct: bool
    tutor_answer_correct: bool
    detected_misconception: str = Field(..., min_length=3)
    overall_summary: str = Field(..., min_length=10)
    strengths: List[str] = Field(default_factory=list)
    teaching_mistakes: List[str] = Field(default_factory=list)
    top_recommendations: List[str] = Field(default_factory=list)
    criteria: Dict[str, CriterionResult]

    @field_validator("criteria")
    @classmethod
    def validate_all_criteria_present(cls, value: Dict[str, CriterionResult]) -> Dict[str, CriterionResult]:
        missing = [k for k in CRITERIA_CONFIG if k not in value]
        if missing:
            raise ValueError(f"Missing required evaluation criteria: {', '.join(missing)}")
        return value


def calculate_weighted_score(criteria: Dict[str, CriterionResult | dict]) -> float:
    """Compute the weighted pedagogical score out of 100."""
    total = 0.0
    for key, meta in CRITERIA_CONFIG.items():
        item = criteria.get(key)
        if item is None:
            continue
        score = item.score if isinstance(item, CriterionResult) else float(item.get("score", 0))
        score = max(0.0, min(100.0, score))
        total += score * float(meta["weight"])
    return round(total, 1)


def get_grade_band(score: float) -> Tuple[str, str, str]:
    """Return (grade_label, hex_color, short_description) for a weighted score."""
    if score >= 88:
        return ("Exemplary", "#10B981", "Highly effective, accurate, scaffolded teaching.")
    if score >= 75:
        return ("Proficient", "#22D3EE", "Strong pedagogy with minor opportunities to deepen.")
    if score >= 60:
        return ("Developing", "#F59E0B", "Partially helpful, but missing key pedagogical elements.")
    if score >= 40:
        return ("Weak", "#F97316", "Notable teaching gaps that risk leaving misconceptions unfixed.")
    return ("Critical", "#EF4444", "Poor or inaccurate tutoring that may actively mislead learners.")


def run_safeguard_checks(
    payload: EvaluationPayload,
    tutor_response: str,
    weighted_score: float,
) -> List[Dict[str, str]]:
    """
    Apply deterministic pedagogical safeguards to detect:
    1. Correct final answer masking poor teaching vs incorrect tutor facts.
    2. Unsupported high scores lacking grounded quotes/evidence.
    3. Inconsistency between tutor correctness and explanation/mistake scores.
    4. Potentially overly harsh or overly lenient scoring without explanation.
    """
    flags: List[Dict[str, str]] = []
    normalized_tutor = " ".join(tutor_response.lower().split())

    # Safeguard 1: Tutor gave an incorrect mathematical/factual answer
    if not payload.tutor_answer_correct:
        if payload.criteria["explanation_quality"].score > 50:
            flags.append(
                {
                    "severity": "warning",
                    "code": "FACTUAL_ACCURACY_CONFLICT",
                    "message": (
                        "Tutor response was flagged as containing an incorrect final answer or fact, "
                        "yet Explanation Quality scored above 50. Score should be reviewed carefully."
                    ),
                }
            )
        flags.append(
            {
                "severity": "critical",
                "code": "INCORRECT_TUTOR_CONTENT",
                "message": (
                    "Safeguard triggered: The AI tutor itself provided an incorrect or misleading answer. "
                    "Pedagogical score capped from appearing 'Exemplary'."
                ),
            }
        )

    # Safeguard 2: Unsupported scoring / weak evidence check
    ungrounded_criteria: List[str] = []
    for key, meta in CRITERIA_CONFIG.items():
        crit = payload.criteria[key]
        ev = crit.evidence.strip().strip('"').strip("'").lower()
        # Check if quoted evidence is suspiciously empty or a placeholder
        if len(ev) < 10 and "no " not in ev and "none" not in ev and "absent" not in ev:
            ungrounded_criteria.append(str(meta["label"]))
        # High score should have at least partial grounding in response text
        elif crit.score >= 70 and len(ev) >= 12:
            ev_words = [w for w in ev.split() if len(w) > 3]
            if ev_words:
                matches = sum(1 for w in ev_words if w in normalized_tutor)
                if matches / len(ev_words) < 0.35:
                    ungrounded_criteria.append(str(meta["label"]))

    if ungrounded_criteria:
        flags.append(
            {
                "severity": "info",
                "code": "EVIDENCE_GROUNDING_CHECK",
                "message": (
                    f"Evidence quotes for {', '.join(ungrounded_criteria)} may be paraphrased rather than "
                    "exact excerpts. Verify against the original tutor text."
                ),
            }
        )

    # Safeguard 3: Distinguish correct answer from effective teaching
    if payload.tutor_answer_correct and weighted_score < 60:
        flags.append(
            {
                "severity": "info",
                "code": "RIGHT_ANSWER_POOR_TEACHING",
                "message": (
                    "Safeguard verified: Although the tutor gave a correct final answer, the response "
                    "scored below 60 because it lacked strong mistake diagnosis or scaffolding."
                ),
            }
        )

    # Safeguard 4: High overall score despite listed teaching mistakes
    if weighted_score >= 85 and len(payload.teaching_mistakes) >= 3:
        flags.append(
            {
                "severity": "warning",
                "code": "SCORE_CRITIQUE_MISMATCH",
                "message": (
                    "Multiple teaching mistakes were detected despite a high overall score (85+). "
                    "Consider re-running evaluation for consistency."
                ),
            }
        )

    return flags


def apply_score_cap_if_needed(weighted_score: float, payload: EvaluationPayload) -> float:
    """Cap overall score at 59.9 when the tutor provides an incorrect final answer."""
    if not payload.tutor_answer_correct and weighted_score > 59.9:
        return 59.9
    return weighted_score


def build_final_evaluation_record(
    *,
    question: str,
    student_answer: str,
    tutor_response: str,
    subject: str,
    difficulty: str,
    tutor_label: str,
    evaluation_mode: str,
    model_name: str,
    payload: EvaluationPayload,
) -> Dict[str, object]:
    """Assemble the complete, validated evaluation result dictionary."""
    raw_score = calculate_weighted_score(payload.criteria)
    safeguards = run_safeguard_checks(payload, tutor_response, raw_score)
    final_score = apply_score_cap_if_needed(raw_score, payload)
    grade_label, grade_color, grade_desc = get_grade_band(final_score)

    return {
        "question": question.strip(),
        "student_answer": student_answer.strip(),
        "tutor_response": tutor_response.strip(),
        "subject": subject,
        "difficulty": difficulty,
        "tutor_label": tutor_label,
        "evaluation_mode": evaluation_mode,
        "model_name": model_name,
        "reference_answer": payload.reference_answer,
        "student_answer_correct": payload.student_answer_correct,
        "tutor_answer_correct": payload.tutor_answer_correct,
        "detected_misconception": payload.detected_misconception,
        "weighted_score": final_score,
        "raw_weighted_score": raw_score,
        "grade_label": grade_label,
        "grade_color": grade_color,
        "grade_description": grade_desc,
        "overall_summary": payload.overall_summary,
        "strengths": payload.strengths,
        "teaching_mistakes": payload.teaching_mistakes,
        "top_recommendations": payload.top_recommendations,
        "safeguard_flags": safeguards,
        "criteria": {k: payload.criteria[k].model_dump() for k in CRITERIA_CONFIG},
    }
