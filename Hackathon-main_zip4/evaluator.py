"""Independent AI Evaluation Engine for EduEval AI.

Evaluates the pedagogical quality of an AI tutor's response across five
weighted criteria using semantic analysis via Google Gemini and strict
JSON/Pydantic validation plus deterministic safeguards.
"""

from __future__ import annotations

import json
import re
from typing import Dict, Optional

from pydantic import ValidationError

from demo_data import DEMO_SCENARIOS, find_matching_demo_scenario
from gemini_client import generate_json, get_api_status
from scoring import EvaluationPayload, build_final_evaluation_record

EVALUATOR_SYSTEM_PROMPT = """You are an independent, rigorous educational evaluation expert assessing the PEDAGOGICAL QUALITY of an AI tutor's response.
You are completely separate from the tutor. Your job is to judge HOW WELL the tutor teaches—NOT merely whether the tutor states the correct final answer.

First, independently solve the student's question to establish the ground-truth `reference_answer`.
Check:
- Is `student_answer` correct? (`student_answer_correct`)
- Does the tutor's response contain a correct answer/fact or does it state an incorrect answer/fact? (`tutor_answer_correct`)
  Note: If the tutor intentionally withholds the final answer to scaffold the student AND all intermediate math/facts are accurate, set `tutor_answer_correct` to true.

Evaluate these EXACT five criteria (0-100 scale):
1. `mistake_identification` (25% weight):
   Did the tutor accurately identify that the student's answer is wrong (or confirm correctness if right)? Penalize if the tutor agrees with a wrong answer or is overly harsh.
2. `error_localization` (25% weight):
   Did the tutor pinpoint the exact step, operation, or misconception behind the student's mistake?
3. `explanation_quality` (20% weight):
   Is the explanation factually accurate, clear, age/difficulty-appropriate, and conceptually sound? Score 0-20 if the tutor states an incorrect fact or formula!
4. `guidance_appropriateness` (20% weight):
   Does the tutor scaffold learning with hints/guiding questions rather than simply dumping the final answer or being vague?
5. `actionable_feedback` (10% weight):
   Does the tutor provide concrete next steps, verification strategies, or follow-up practice?

CRITICAL SAFEGUARDS:
- Do NOT reward a correct final answer with high scores if the tutor just dumps the answer without diagnosing the mistake or scaffolding.
- For EVERY criterion, `evidence` MUST be a direct quote from the tutor response (or explicitly note what is absent if nothing relevant appears).
- Every score must be justified by `reasoning`.
- Be objective, consistent, and calibrated across the full 0-100 range.

Return ONLY valid JSON matching this exact schema (no markdown fences, no commentary outside JSON):
{
  "reference_answer": "string",
  "student_answer_correct": true or false,
  "tutor_answer_correct": true or false,
  "detected_misconception": "string",
  "overall_summary": "string",
  "strengths": ["string", ...],
  "teaching_mistakes": ["string", ...],
  "top_recommendations": ["string", ...],
  "criteria": {
    "mistake_identification": {
      "score": number,
      "reasoning": "string",
      "evidence": "string",
      "weaknesses": ["string", ...],
      "improvement_suggestions": ["string", ...]
    },
    "error_localization": { ... },
    "explanation_quality": { ... },
    "guidance_appropriateness": { ... },
    "actionable_feedback": { ... }
  }
}"""


def _extract_json_object(raw_text: str) -> str:
    """Strip markdown code fences and isolate the first valid JSON object."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned, flags=re.IGNORECASE)
    candidates = [fence_match.group(1).strip(), cleaned] if fence_match else [cleaned]
    decoder = json.JSONDecoder()
    for text in candidates:
        try:
            obj = json.loads(text)
            if isinstance(obj, dict):
                return json.dumps(obj)
        except (json.JSONDecodeError, ValueError):
            pass
        idx = text.find("{")
        while idx != -1:
            try:
                obj, _ = decoder.raw_decode(text, idx)
                if isinstance(obj, dict):
                    return json.dumps(obj)
            except (json.JSONDecodeError, ValueError):
                pass
            idx = text.find("{", idx + 1)
    return cleaned


def _find_exact_demo_evaluation(question: str, student_answer: str, tutor_response: str) -> Optional[dict]:
    """Match an exact built-in demo scenario (including poor vs strong tutor variants)."""
    q_norm = " ".join(question.lower().split())
    a_norm = " ".join(student_answer.lower().split())
    t_norm = " ".join(tutor_response.lower().split())

    for scenario in DEMO_SCENARIOS:
        sq = " ".join(str(scenario["question"]).lower().split())
        sa = " ".join(str(scenario["student_answer"]).lower().split())
        st = " ".join(str(scenario["tutor_response"]).lower().split())
        if q_norm == sq and a_norm == sa and t_norm == st:
            return scenario
    return None


def evaluate_tutor_response(
    *,
    question: str,
    student_answer: str,
    tutor_response: str,
    subject: str = "Mathematics",
    difficulty: str = "Elementary",
    tutor_label: str = "AI Tutor",
    force_demo: bool = False,
) -> Dict[str, object]:
    """
    Evaluate an AI tutor's response independently across all five pedagogical criteria.
    Returns {"ok": True, "result": <validated record dict>, "notice": Optional[str]}
    or {"ok": False, "error": <message>}.
    """
    question = question.strip()
    student_answer = student_answer.strip()
    tutor_response = tutor_response.strip()

    if not question:
        return {"ok": False, "error": "Student question is required."}
    if not student_answer:
        return {"ok": False, "error": "Student attempted answer is required."}
    if len(tutor_response) < 5:
        return {"ok": False, "error": "Please provide a valid AI tutor response to evaluate."}

    api_status = get_api_status()

    # Live Gemini semantic evaluation
    if api_status["ready"] and not force_demo:
        user_prompt = (
            f"Subject: {subject}\n"
            f"Difficulty Level: {difficulty}\n"
            f"Student Question: {question}\n"
            f"Student Attempted Answer: {student_answer}\n"
            f"AI Tutor Label: {tutor_label}\n"
            f"AI Tutor Response:\n\"\"\"\n{tutor_response}\n\"\"\"\n\n"
            "Evaluate the AI tutor response using the exact JSON schema and pedagogical rubric."
        )
        raw_json, error, model_name = generate_json(
            system_instruction=EVALUATOR_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            temperature=0.1,
        )
        if error:
            # Graceful fallback for demo scenarios if API fails
            demo_match = _find_exact_demo_evaluation(question, student_answer, tutor_response)
            if demo_match:
                payload = EvaluationPayload.model_validate(demo_match["evaluation"])
                record = build_final_evaluation_record(
                    question=question,
                    student_answer=student_answer,
                    tutor_response=tutor_response,
                    subject=subject,
                    difficulty=difficulty,
                    tutor_label=tutor_label,
                    evaluation_mode="Demo Mode (API Fallback)",
                    model_name="synthetic-demo",
                    payload=payload,
                )
                return {
                    "ok": True,
                    "result": record,
                    "notice": f"{error} Loaded curated Demo Mode evaluation instead.",
                }
            return {"ok": False, "error": error}

        try:
            parsed = json.loads(_extract_json_object(raw_json or ""))
            payload = EvaluationPayload.model_validate(parsed)
        except (json.JSONDecodeError, ValidationError, ValueError) as exc:
            return {
                "ok": False,
                "error": (
                    "The evaluator model returned an invalid or incomplete structured JSON response. "
                    f"Validation details: {str(exc)[:220]}"
                ),
            }

        record = build_final_evaluation_record(
            question=question,
            student_answer=student_answer,
            tutor_response=tutor_response,
            subject=subject,
            difficulty=difficulty,
            tutor_label=tutor_label,
            evaluation_mode="Live Gemini Mode",
            model_name=model_name,
            payload=payload,
        )
        return {"ok": True, "result": record, "notice": None}

    # Demo Mode: exact match on synthetic scenarios first
    exact_demo = _find_exact_demo_evaluation(question, student_answer, tutor_response)
    if exact_demo:
        payload = EvaluationPayload.model_validate(exact_demo["evaluation"])
        record = build_final_evaluation_record(
            question=question,
            student_answer=student_answer,
            tutor_response=tutor_response,
            subject=subject,
            difficulty=difficulty,
            tutor_label=tutor_label,
            evaluation_mode="Demo Mode (Curated Synthetic)",
            model_name="synthetic-demo",
            payload=payload,
        )
        eval_notice = (
            "Demo Mode is enabled—uncheck **Use Demo Mode** to run live semantic Gemini evaluation."
            if api_status["ready"]
            else (
                "Evaluated using a curated synthetic benchmark in Demo Mode. "
                "Add `GEMINI_API_KEY` to `.streamlit/secrets.toml` to run live semantic Gemini evaluation."
            )
        )
        return {
            "ok": True,
            "result": record,
            "notice": eval_notice,
        }

    # Partial match on question + answer? Provide clearly labeled notice
    q_match = find_matching_demo_scenario(question, student_answer)
    if q_match and force_demo:
        payload = EvaluationPayload.model_validate(q_match["evaluation"])
        record = build_final_evaluation_record(
            question=question,
            student_answer=student_answer,
            tutor_response=tutor_response,
            subject=subject,
            difficulty=difficulty,
            tutor_label=tutor_label,
            evaluation_mode="Demo Mode (Scenario Reference)",
            model_name="synthetic-demo",
            payload=payload,
        )
        return {
            "ok": True,
            "result": record,
            "notice": (
                "You modified the tutor response while in Demo Mode. Configure `GEMINI_API_KEY` in "
                "`.streamlit/secrets.toml` for live semantic evaluation of custom tutor responses."
            ),
        }

    # Structural offline preview (explicitly labeled as NOT semantic evaluation)
    return {
        "ok": False,
        "error": (
            "Live Gemini API key is required to semantically evaluate custom tutor responses. "
            "In Demo Mode, select one of the built-in demonstration scenarios (e.g., `5 × 4` Strong Tutor, "
            "`5 × 4` Poor Tutor, Algebra Answer Dump, Physics F=ma, or Binary Search) to inspect full "
            "pedagogical evaluation reports, or configure `GEMINI_API_KEY` in `.streamlit/secrets.toml`."
        ),
    }
