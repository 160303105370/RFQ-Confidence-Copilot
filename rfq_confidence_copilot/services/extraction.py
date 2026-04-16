import json
import re
from typing import Any, Dict

from groq import Groq


RFQ_EXTRACTION_PROMPT = """
You are an industrial sales assistant.
Extract structured information from inbound RFQ emails.

Return ONLY valid JSON.
Do not include markdown.
Do not include any explanation outside JSON.

Use this exact schema:
{
  "product_type": "",
  "material": "",
  "size_inches": "",
  "pressure_rating": "",
  "brand_or_series": "",
  "industry": "",
  "quantity": "",
  "urgency": "",
  "customer_intent": "",
  "missing_fields": [],
  "clarifying_questions": [],
  "short_summary": ""
}

Rules:
- If a field is unknown, use "".
- missing_fields should list important fields that are missing.
- clarifying_questions should be concise and useful.
- customer_intent should usually be one of: "RFQ", "order", "support", "other".
- short_summary should be a 1-2 sentence plain English summary.
"""


def safe_json_loads(text: str) -> Dict[str, Any]:
    cleaned = text.strip()

    # Groq usually follows the JSON-only prompt, but this keeps retries from failing on fences.
    cleaned = re.sub(r"^```json", "", cleaned, flags=re.IGNORECASE).strip()
    cleaned = re.sub(r"^```", "", cleaned).strip()
    cleaned = re.sub(r"```$", "", cleaned).strip()

    return json.loads(cleaned)


class RfqExtractor:
    def __init__(self, api_key: str, model: str):
        self.model = model
        self.client = Groq(api_key=api_key)

    def extract(self, email_text: str) -> Dict[str, Any]:
        user_prompt = f"""
Extract information from this email:

EMAIL:
{email_text}
"""

        response = self.client.chat.completions.create(
            model=self.model,
            temperature=0.2,
            messages=[
                {"role": "system", "content": RFQ_EXTRACTION_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        )

        raw_text = response.choices[0].message.content
        return safe_json_loads(raw_text)
