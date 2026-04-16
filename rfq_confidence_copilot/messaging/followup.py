from typing import Any, Dict


def make_followup_message(extracted: Dict[str, Any]) -> str:
    questions = extracted.get("clarifying_questions", [])

    if not questions:
        return (
            "Could you share a few more specs so we can identify the exact part "
            "and provide an accurate quote?"
        )

    lines = "\n".join([f"- {question}" for question in questions[:4]])
    return (
        "Thanks for your request. Before we send the most accurate quote, "
        "could you please clarify:\n\n"
        f"{lines}"
    )
