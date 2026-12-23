"""Independent AI Tutor module for EduEval AI.

Designed to teach pedagogically—identifying mistakes, explaining concepts,
offering hints, and guiding learners toward understanding rather than
merely giving away final answers.
"""

from __future__ import annotations

from typing import Dict

from demo_data import find_matching_demo_scenario
from gemini_client import generate_text, get_api_status

TUTOR_SYSTEM_PROMPT = """You are an expert, empathetic, pedagogically skilled AI tutor.
Your goal is to TEACH the student, NOT simply hand them the final answer.

Follow these rules in every response:
1. Acknowledge the student's effort respectfully and state clearly whether their answer is correct or needs revision.
2. Diagnose the specific misconception or step where the student likely went wrong.
3. Explain the underlying concept accurately at the requested subject and difficulty level, using an intuitive example or analogy.
4. Guide the student step-by-step with a hint or prompting question so they can reach the correct answer themselves (do NOT spoil the final answer on the first turn if they got it wrong—guide them to finish the last step).
5. End with a concrete next step, verification strategy, or quick follow-up practice problem.

Keep the response clear, concise, encouraging, and well-structured (120-200 words)."""


def generate_tutor_response(
    *,
    question: str,
    student_answer: str,
    subject: str,
    difficulty: str,
    force_demo: bool = False,
) -> Dict[str, object]:
    """Generate a tutoring response using Gemini API (or Demo Mode fallback)."""
    question = question.strip()
    student_answer = student_answer.strip()

    if not question:
        return {"ok": False, "error": "Please enter a student question."}
    if not student_answer:
        return {"ok": False, "error": "Please enter the student's attempted answer."}

    api_status = get_api_status()

    # Try Live Gemini Mode first unless user forced Demo Mode
    if api_status["ready"] and not force_demo:
        user_prompt = (
            f"Subject: {subject}\n"
            f"Difficulty Level: {difficulty}\n"
            f"Student Question: {question}\n"
            f"Student Attempted Answer: {student_answer}\n\n"
            "Write a pedagogically strong tutoring response that follows all 5 rules."
        )
        text, error, model_name = generate_text(
            system_instruction=TUTOR_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            temperature=0.45,
        )
        if text and not error:
            return {
                "ok": True,
                "tutor_response": text,
                "mode": "Live Gemini Mode",
                "model_name": model_name,
                "tutor_label": f"Gemini Tutor ({model_name})",
                "notice": None,
            }
        # If API call failed, fall back gracefully if a matching demo scenario exists
        fallback = find_matching_demo_scenario(question, student_answer)
        if fallback:
            return {
                "ok": True,
                "tutor_response": str(fallback["tutor_response"]),
                "mode": "Demo Mode (API Fallback)",
                "model_name": "synthetic-demo",
                "tutor_label": str(fallback["tutor_label"]),
                "notice": f"{error} Showing curated Demo Mode response instead.",
            }
        return {"ok": False, "error": error or "Failed to generate tutoring response."}

    # Demo Mode path
    matched = find_matching_demo_scenario(question, student_answer)
    if matched:
        notice = (
            "Demo Mode is enabled—uncheck **Use Demo Mode** to generate a live Gemini AI tutoring response."
            if api_status["ready"]
            else (
                "Running in Demo Mode using a synthetic example. Configure `GEMINI_API_KEY` "
                "in `.streamlit/secrets.toml` for live AI tutoring on any question."
            )
        )
        return {
            "ok": True,
            "tutor_response": str(matched["tutor_response"]),
            "mode": "Demo Mode",
            "model_name": "synthetic-demo",
            "tutor_label": str(matched["tutor_label"]),
            "notice": notice,
        }

    # Structured educational demo template for custom inputs when offline
    demo_response = (
        f"Thanks for giving this {subject} problem a try! Let's take a closer look at your answer "
        f"(\"{student_answer}\") for the question: \"{question}\".\n\n"
        "First, pause and double-check the exact operation or concept the question is asking for. "
        "Break the problem into smaller, manageable steps and compare each step with your attempt.\n\n"
        "Hint: Write down the core rule or definition that applies at the "
        f"{difficulty.lower()} level, plug in the given values one by one, and verify whether "
        "your result makes intuitive sense.\n\n"
        "Next step: Revise your final step using this check, and then try one similar practice "
        "problem to confirm the concept sticks!"
    )
    template_notice = (
        "Demo Mode is enabled—uncheck **Use Demo Mode** to generate a live Gemini AI tutoring response."
        if api_status["ready"]
        else (
            "Live Gemini API is not configured, so a structured Demo Mode preview was generated. "
            "Try the built-in `5 × 4` demo or add your `GEMINI_API_KEY` in `.streamlit/secrets.toml` "
            "for real AI tutoring."
        )
    )
    return {
        "ok": True,
        "tutor_response": demo_response,
        "mode": "Demo Mode (Template Preview)",
        "model_name": "demo-template",
        "tutor_label": "Demo Tutor (Preview)",
        "notice": template_notice,
    }
