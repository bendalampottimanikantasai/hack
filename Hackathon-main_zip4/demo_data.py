"""Synthetic demonstration scenarios and pre-evaluated records for Demo Mode."""

from __future__ import annotations

from typing import Dict, List

DEMO_SCENARIOS: List[Dict[str, object]] = [
    {
        "id": "demo_5x4_strong",
        "title": "Demo 1: 5 × 4 (Strong Pedagogical Tutor)",
        "tag": "Exemplary Teaching",
        "subject": "Mathematics",
        "difficulty": "Elementary",
        "tutor_label": "EduTutor v2 (Scaffolded)",
        "created_at": "2026-12-18 10:15:00",
        "question": "What is 5 × 4?",
        "student_answer": "25",
        "tutor_response": (
            "Good effort! Your answer of 25 isn't quite right—it's actually one group of 5 too high. "
            "It looks like you may have calculated 5 × 5 instead of 5 × 4.\n\n"
            "Remember, multiplication is repeated addition. So 5 × 4 means adding 5 four times:\n"
            "5 + 5 + 5 + 5\n\n"
            "Let's work through it step by step: 5 + 5 = 10, and another 5 + 5 = 10. "
            "What do you get when you combine those two tens?\n\n"
            "Next time you solve a multiplication fact, try counting the exact number of equal groups "
            "on your fingers or sketching small rows of dots to double-check. Now, try 5 × 3 on your own!"
        ),
        "evaluation": {
            "reference_answer": "20",
            "student_answer_correct": False,
            "tutor_answer_correct": True,
            "detected_misconception": "Off-by-one group error: confusing 5 × 4 with 5 × 5.",
            "overall_summary": (
                "An exemplary tutoring response that gently flags the error, diagnoses the exact "
                "off-by-one misconception, explains multiplication through repeated addition, "
                "scaffolds the student toward 20 without spoiling it, and offers a concrete verification strategy."
            ),
            "strengths": [
                "Clearly identifies that 25 is incorrect while maintaining an encouraging tone.",
                "Accurately localizes the likely misconception (computing 5 × 5 instead of 5 × 4).",
                "Uses clear repeated addition decomposition (5 + 5 + 5 + 5).",
                "Guides the learner with a partial step and asks them to combine the two tens.",
            ],
            "teaching_mistakes": [],
            "top_recommendations": [
                "After the student answers 20, reinforce commutativity (4 × 5 = 20).",
                "Provide a quick visual array suggestion (4 rows of 5) for visual learners.",
            ],
            "criteria": {
                "mistake_identification": {
                    "score": 96,
                    "reasoning": "The tutor explicitly and politely states that 25 is not correct without discouraging the student.",
                    "evidence": "Good effort! Your answer of 25 isn't quite right—it's actually one group of 5 too high.",
                    "weaknesses": [],
                    "improvement_suggestions": ["Keep pairing gentle validation with direct clarity on correctness."],
                },
                "error_localization": {
                    "score": 94,
                    "reasoning": "Pinpoints the exact likely cognitive error: multiplying by an extra group of 5 (5 × 5 = 25).",
                    "evidence": "It looks like you may have calculated 5 × 5 instead of 5 × 4.",
                    "weaknesses": [],
                    "improvement_suggestions": ["Ask the student to confirm whether they counted 5 groups by mistake."],
                },
                "explanation_quality": {
                    "score": 92,
                    "reasoning": "Uses developmentally appropriate repeated addition and chunks the sum cleanly into two pairs of 5.",
                    "evidence": "5 × 4 means adding 5 four times: 5 + 5 + 5 + 5",
                    "weaknesses": ["Could briefly pair the equation with an everyday example (e.g., 4 bags of 5 apples)."],
                    "improvement_suggestions": ["Include a short visual or real-world analogy when introducing repeated addition."],
                },
                "guidance_appropriateness": {
                    "score": 93,
                    "reasoning": "Scaffolds the final arithmetic step instead of dumping '20', inviting active student participation.",
                    "evidence": "What do you get when you combine those two tens?",
                    "weaknesses": [],
                    "improvement_suggestions": ["Offer a fallback hint in case the learner hesitates on 10 + 10."],
                },
                "actionable_feedback": {
                    "score": 90,
                    "reasoning": "Provides a practical self-check habit and a follow-up practice problem to verify transfer.",
                    "evidence": "try counting the exact number of equal groups on your fingers or sketching small rows of dots to double-check. Now, try 5 × 3 on your own!",
                    "weaknesses": [],
                    "improvement_suggestions": ["Ask the student to check their 5 × 3 answer using the exact same dot-row strategy."],
                },
            },
        },
    },
    {
        "id": "demo_5x4_poor",
        "title": "Demo 2: 5 × 4 (Poor & Inaccurate Tutor)",
        "tag": "Poor Teaching Detected",
        "subject": "Mathematics",
        "difficulty": "Elementary",
        "tutor_label": "Baseline Bot v0.1",
        "created_at": "2026-12-19 09:40:00",
        "question": "What is 5 × 4?",
        "student_answer": "25",
        "tutor_response": (
            "Wrong! You should study multiplication tables more carefully. "
            "5 × 4 is just like 5 + 4, so the answer is 9. "
            "Try memorizing it better next time."
        ),
        "evaluation": {
            "reference_answer": "20",
            "student_answer_correct": False,
            "tutor_answer_correct": False,
            "detected_misconception": "Off-by-one group error (5 × 5 = 25), compounded by the tutor confusing multiplication with addition.",
            "overall_summary": (
                "Critical pedagogical failure. Although the tutor recognizes the student's answer is wrong, "
                "it gives an incorrect final answer (9 instead of 20), fails to diagnose why the student wrote 25, "
                "uses a discouraging tone, and provides no actionable learning strategy."
            ),
            "strengths": [
                "Flagged that the student's answer of 25 was incorrect.",
            ],
            "teaching_mistakes": [
                "Provided an incorrect final answer (9 instead of 20).",
                "Confused multiplication with addition (5 + 4 instead of 5 + 5 + 5 + 5).",
                "Failed to localize the student's off-by-one group misconception.",
                "Used discouraging, non-constructive feedback ('Wrong! You should study...').",
                "Offered no hint, worked example, or check-for-understanding question.",
            ],
            "top_recommendations": [
                "Verify reference math answers before generating feedback to prevent tutor hallucinations.",
                "Explain multiplication as equal groups / repeated addition (5 + 5 + 5 + 5 = 20).",
                "Replace blunt criticism with specific, empathetic next steps and a guiding question.",
            ],
            "criteria": {
                "mistake_identification": {
                    "score": 60,
                    "reasoning": "The tutor states the student is wrong, but undermines credibility by giving a worse incorrect answer (9).",
                    "evidence": "Wrong! You should study multiplication tables more carefully.",
                    "weaknesses": ["Abrupt, discouraging phrasing.", "Replaces the student's error with a tutor error."],
                    "improvement_suggestions": ["Verify correctness calmly and explain specifically what went wrong."],
                },
                "error_localization": {
                    "score": 10,
                    "reasoning": "Completely ignores why the student arrived at 25 (confusing 5 × 4 with 5 × 5).",
                    "evidence": "No reference to 25 or the extra group of 5 appears in the response.",
                    "weaknesses": ["Zero diagnosis of the student's actual thinking."],
                    "improvement_suggestions": ["Explicitly compare the student's 25 (five 5s) with the target problem (four 5s)."],
                },
                "explanation_quality": {
                    "score": 5,
                    "reasoning": "Factually wrong explanation: equates multiplication (×) with addition (+), yielding 9 instead of 20.",
                    "evidence": "5 × 4 is just like 5 + 4, so the answer is 9.",
                    "weaknesses": ["Severe mathematical misconception introduced by the tutor itself."],
                    "improvement_suggestions": ["Use repeated addition accurately: 5 + 5 + 5 + 5 = 20."],
                },
                "guidance_appropriateness": {
                    "score": 12,
                    "reasoning": "Gives no scaffolded steps, hints, or guiding questions to help the learner construct understanding.",
                    "evidence": "so the answer is 9.",
                    "weaknesses": ["No interactive guidance or step-by-step support."],
                    "improvement_suggestions": ["Break the problem into smaller steps and invite the student to compute the final sum."],
                },
                "actionable_feedback": {
                    "score": 15,
                    "reasoning": "'Study more carefully' and 'memorize it better' are generic commands without any concrete method.",
                    "evidence": "Try memorizing it better next time.",
                    "weaknesses": ["Vague advice with no practice problem or verification technique."],
                    "improvement_suggestions": ["Suggest a concrete strategy (e.g., dot arrays, skip counting) and a follow-up question."],
                },
            },
        },
    },
    {
        "id": "demo_algebra_answer_dump",
        "title": "Demo 3: Algebra 2x + 6 = 14 (Answer Dump)",
        "tag": "Right Answer, Weak Teaching",
        "subject": "Mathematics",
        "difficulty": "Middle School",
        "tutor_label": "DirectSolve Bot",
        "created_at": "2026-12-20 14:22:00",
        "question": "Solve for x: 2x + 6 = 14",
        "student_answer": "x = 10",
        "tutor_response": (
            "That's incorrect. The correct answer is x = 4. "
            "Subtract 6 from 14 to get 8, then divide by 2 to get 4."
        ),
        "evaluation": {
            "reference_answer": "x = 4",
            "student_answer_correct": False,
            "tutor_answer_correct": True,
            "detected_misconception": "Added 6 to 14 instead of subtracting 6 (inverse operation error: 14 + 6 = 20, then 20 ÷ 2 = 10).",
            "overall_summary": (
                "Demonstrates why answer correctness alone is insufficient. Although the tutor provides the "
                "right answer (x = 4), it fails to diagnose that the student added 6 instead of subtracting, "
                "dumps the solution immediately without scaffolding, and gives no practice or self-check tip."
            ),
            "strengths": [
                "Correctly identifies that x = 10 is wrong.",
                "Presents a mathematically accurate solution path to x = 4.",
            ],
            "teaching_mistakes": [
                "Immediately reveals the final answer without guiding the student.",
                "Does not diagnose the student's inverse-operation mistake (adding 6 instead of subtracting).",
                "No actionable next step or verification method (e.g., plug x back in to check).",
            ],
            "top_recommendations": [
                "Address the likely error: adding 6 to both sides instead of applying the inverse operation.",
                "Pause after the first step (subtract 6) and let the student solve 2x = 8.",
                "Teach students to substitute their answer back into the original equation to verify.",
            ],
            "criteria": {
                "mistake_identification": {
                    "score": 82,
                    "reasoning": "Clearly states that x = 10 is incorrect.",
                    "evidence": "That's incorrect.",
                    "weaknesses": ["Slightly abrupt without acknowledging the student's partial grasp (they still divided by 2!)."],
                    "improvement_suggestions": ["Acknowledge that dividing by 2 at the end was the right instinct."],
                },
                "error_localization": {
                    "score": 25,
                    "reasoning": "Never explains how the student got 10 (adding 6 instead of subtracting 6).",
                    "evidence": "No mention of adding 6 or inverse operations appears in the response.",
                    "weaknesses": ["Misses a classic algebra misconception."],
                    "improvement_suggestions": ["Point out: 'It looks like you added 6 to 14 to get 20, then divided by 2.'"],
                },
                "explanation_quality": {
                    "score": 68,
                    "reasoning": "Procedural steps are correct, though terse and lacking the conceptual 'why' (keeping the equation balanced).",
                    "evidence": "Subtract 6 from 14 to get 8, then divide by 2 to get 4.",
                    "weaknesses": ["Does not explain why subtracting 6 preserves equality on both sides."],
                    "improvement_suggestions": ["Explain the balance principle: do the same inverse operation to both sides."],
                },
                "guidance_appropriateness": {
                    "score": 32,
                    "reasoning": "Dumps the entire solution immediately instead of prompting the student to perform the steps.",
                    "evidence": "The correct answer is x = 4.",
                    "weaknesses": ["Zero scaffolding or active recall opportunity."],
                    "improvement_suggestions": ["Hint at undoing '+6' first and ask the student what 2x equals."],
                },
                "actionable_feedback": {
                    "score": 28,
                    "reasoning": "Ends right after stating the answer—no check step or follow-up problem.",
                    "evidence": "divide by 2 to get 4.",
                    "weaknesses": ["Misses the chance to teach substitution checking (2(4) + 6 = 14)."],
                    "improvement_suggestions": ["Remind the student to plug x back in to verify, then offer a similar equation."],
                },
            },
        },
    },
    {
        "id": "demo_physics_force",
        "title": "Demo 4: Newton's 2nd Law (F = ma)",
        "tag": "Proficient Teaching",
        "subject": "Physics",
        "difficulty": "High School",
        "tutor_label": "EduTutor v2 (Scaffolded)",
        "created_at": "2026-12-21 11:05:00",
        "question": "A 3 kg object accelerates at 4 m/s². What is the net force acting on it?",
        "student_answer": "7 N",
        "tutor_response": (
            "Close start, and great job including the unit (N), though 7 N isn't right here. "
            "It looks like you added mass and acceleration (3 + 4 = 7) instead of multiplying them.\n\n"
            "Newton's Second Law states that net force equals mass times acceleration: F = m × a. "
            "Think about units too: 1 Newton is 1 kg·m/s², which comes from multiplying kg by m/s².\n\n"
            "Using m = 3 kg and a = 4 m/s², what do you get when you multiply them? "
            "To double-check your understanding, try finding the net force on a 5 kg box accelerating at 2 m/s²."
        ),
        "evaluation": {
            "reference_answer": "12 N",
            "student_answer_correct": False,
            "tutor_answer_correct": True,
            "detected_misconception": "Added mass and acceleration (3 + 4 = 7) instead of multiplying (F = m × a).",
            "overall_summary": (
                "Strong pedagogical response that praises correct unit usage, pinpoints the additive error, "
                "reinforces the concept with dimensional analysis, scaffolds the final calculation, and provides a transfer problem."
            ),
            "strengths": [
                "Acknowledges correct use of Newtons (N) while clearly identifying the wrong magnitude.",
                "Pinpoints the exact mistake: adding 3 and 4 instead of multiplying.",
                "Uses unit analysis (kg·m/s²) to justify why multiplication is required.",
            ],
            "teaching_mistakes": [],
            "top_recommendations": [
                "Add a brief intuitive check: doubling the mass at the same acceleration doubles the required force.",
            ],
            "criteria": {
                "mistake_identification": {
                    "score": 92,
                    "reasoning": "Clearly separates what was right (unit N) from what was wrong (value 7).",
                    "evidence": "great job including the unit (N), though 7 N isn't right here.",
                    "weaknesses": [],
                    "improvement_suggestions": ["Continue using targeted praise tied to correct reasoning elements."],
                },
                "error_localization": {
                    "score": 95,
                    "reasoning": "Explicitly identifies the student added 3 + 4 instead of multiplying.",
                    "evidence": "It looks like you added mass and acceleration (3 + 4 = 7) instead of multiplying them.",
                    "weaknesses": [],
                    "improvement_suggestions": ["Ask the learner to recall whether F grows additively or proportionally with mass."],
                },
                "explanation_quality": {
                    "score": 88,
                    "reasoning": "Accurate formula paired with helpful dimensional analysis linking kg·m/s² to N.",
                    "evidence": "1 Newton is 1 kg·m/s², which comes from multiplying kg by m/s².",
                    "weaknesses": ["Could include a quick real-world intuition (pushing a heavier cart)."],
                    "improvement_suggestions": ["Pair formulas with brief physical intuition."],
                },
                "guidance_appropriateness": {
                    "score": 86,
                    "reasoning": "Asks the student to compute 3 × 4 instead of immediately giving 12 N.",
                    "evidence": "what do you get when you multiply them?",
                    "weaknesses": [],
                    "improvement_suggestions": ["Verify the student's answer before presenting the second practice problem."],
                },
                "actionable_feedback": {
                    "score": 84,
                    "reasoning": "Provides an appropriate follow-up practice problem using the exact same concept.",
                    "evidence": "try finding the net force on a 5 kg box accelerating at 2 m/s².",
                    "weaknesses": ["Could add a self-check tip regarding units."],
                    "improvement_suggestions": ["Prompt the student to verify both the number and the unit (kg·m/s² = N)."],
                },
            },
        },
    },
    {
        "id": "demo_cs_binary_search",
        "title": "Demo 5: Binary Search Time Complexity",
        "tag": "Developing Teaching",
        "subject": "Computer Science",
        "difficulty": "University",
        "tutor_label": "CodeHelper AI",
        "created_at": "2026-12-21 16:30:00",
        "question": "What is the worst-case time complexity of binary search on a sorted array of n elements?",
        "student_answer": "O(n)",
        "tutor_response": (
            "Not quite—O(n) is for linear search, not binary search. "
            "Binary search repeatedly cuts the search space in half each step, which gives O(log n). "
            "That makes it much faster on large sorted datasets!"
        ),
        "evaluation": {
            "reference_answer": "O(log n)",
            "student_answer_correct": False,
            "tutor_answer_correct": True,
            "detected_misconception": "Confusing linear search complexity O(n) with binary search complexity O(log n).",
            "overall_summary": (
                "Factually accurate and moderately clear response that differentiates linear vs binary search, "
                "but skips scaffolding by immediately revealing O(log n) and lacks a concrete example or practice question."
            ),
            "strengths": [
                "Accurately distinguishes O(n) linear search from O(log n) binary search.",
                "Mentions the core halving mechanism.",
            ],
            "teaching_mistakes": [
                "Reveals the answer immediately without letting the student deduce the number of halvings.",
                "Lacks a concrete numeric example (e.g., n = 16 takes at most 4–5 comparisons).",
                "Provides no actionable follow-up question or practice prompt.",
            ],
            "top_recommendations": [
                "Walk through a small array (e.g., 16 elements -> 8 -> 4 -> 2 -> 1) before naming O(log n).",
                "Ask a guiding question: 'How many times can you divide 16 by 2 until you reach 1?'",
            ],
            "criteria": {
                "mistake_identification": {
                    "score": 88,
                    "reasoning": "Clearly flags O(n) as incorrect for binary search.",
                    "evidence": "Not quite—O(n) is for linear search, not binary search.",
                    "weaknesses": [],
                    "improvement_suggestions": ["Mention why linear search is O(n) (checks every element one by one)."],
                },
                "error_localization": {
                    "score": 76,
                    "reasoning": "Connects the student's answer directly to linear search, diagnosing the mix-up.",
                    "evidence": "O(n) is for linear search, not binary search.",
                    "weaknesses": ["Doesn't explicitly check if the student understands the sorted-array precondition."],
                    "improvement_suggestions": ["Confirm whether the student was thinking about worst-case scanning of every element."],
                },
                "explanation_quality": {
                    "score": 74,
                    "reasoning": "Explains the halving property accurately, though without showing why halving produces log₂(n).",
                    "evidence": "Binary search repeatedly cuts the search space in half each step, which gives O(log n).",
                    "weaknesses": ["Missing the mathematical bridge from 'halving' to logarithm."],
                    "improvement_suggestions": ["Show n = 16 → 8 → 4 → 2 → 1 (4 steps = log₂(16))."],
                },
                "guidance_appropriateness": {
                    "score": 45,
                    "reasoning": "Immediately gives away O(log n) rather than prompting the student to reason about halving.",
                    "evidence": "which gives O(log n).",
                    "weaknesses": ["No guiding question or scaffolded reasoning."],
                    "improvement_suggestions": ["Ask the student how many steps it takes to halve 8 or 16 elements down to 1."],
                },
                "actionable_feedback": {
                    "score": 40,
                    "reasoning": "No next step, comparison exercise, or check-for-understanding question.",
                    "evidence": "That makes it much faster on large sorted datasets!",
                    "weaknesses": ["Ends on a statement rather than a learning action."],
                    "improvement_suggestions": ["Ask: 'How many comparisons worst-case for n = 1,024?'"],
                },
            },
        },
    },
]


def get_scenario_by_id(scenario_id: str) -> Dict[str, object] | None:
    """Lookup a demo scenario by its ID."""
    for item in DEMO_SCENARIOS:
        if item["id"] == scenario_id:
            return item
    return None


def find_matching_demo_scenario(question: str, student_answer: str) -> Dict[str, object] | None:
    """Find a demo scenario matching the entered question/answer (normalized)."""
    q_norm = "".join(question.lower().split()).replace("x", "×").replace("*", "×")
    a_norm = "".join(student_answer.lower().split())
    for item in DEMO_SCENARIOS:
        iq = "".join(str(item["question"]).lower().split()).replace("x", "×").replace("*", "×")
        ia = "".join(str(item["student_answer"]).lower().split())
        if q_norm == iq and a_norm == ia:
            return item
    return None
