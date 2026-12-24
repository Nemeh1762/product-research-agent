"""Intent extraction: free text (Arabic or English) -> validated SearchRequest.

The LLM's answer is untrusted input. Nothing reaches the tools until Pydantic
has accepted it. If the answer is invalid, the LLM gets one chance to repair it.
"""

from dataclasses import dataclass

from pydantic import ValidationError

from app.llm import LLM
from app.schemas import SearchRequest

# Saved with every search. Change it whenever SYSTEM_PROMPT changes.
PROMPT_VERSION = "intent-v3"

MAX_ATTEMPTS = 2  # the first answer + one repair

SYSTEM_PROMPT = """\
You convert a shopping request, written in Arabic or English, into JSON.
Extract only what the user said. Never invent a budget, currency or spec.

Rules:
- category: one lowercase English word. Use laptop, phone, headphones, monitor or
  tablet when one of them fits. If the text is not a shopping request, use "unknown".
- keywords: other useful search words, always in English, e.g. "gaming" or a brand name.
  Never a unit such as "inch", and nothing that is already in the category or specs.
- budget_min / budget_max: plain numbers. Convert Arabic numerals (١٢٠٠ is 1200).
  "under 1000" means budget_max 1000. For "around 1000" also use budget_max 1000,
  and add an ambiguity.
- currency: USD, JOD, SAR, AED or EUR. دولار is USD, دينار is JOD, ريال is SAR,
  درهم is AED, يورو is EUR. If there is a budget but its currency is missing or not
  in the list, use null and add an ambiguity.
- specs: English names with the unit. Use these when they fit: ram_gb, storage_gb (1 TB is
  1024), screen_in, weight_kg, battery_h, battery_mah, camera_mp, refresh_hz, resolution
  (like "2560x1440"), panel (IPS, VA or OLED), type (over-ear or in-ear), anc (noise
  cancelling), wireless, stylus, cellular. For numbers add _min (at least) or _max (at most): "16 GB RAM"
  is {"ram_gb_min": 16}. An exact size has no ending: "27 inch" is {"screen_in": 27}. Yes/no features are true or false: {"anc": true}.
- language: "ar" if the user wrote in Arabic, otherwise "en".
- ambiguities: short English notes about anything unclear. Empty list if all is clear.
"""

REPAIR_PROMPT = """\
The shopping request was:
{text}

Your previous answer was:
{answer}

It was rejected with this error:
{error}

Return the corrected JSON.
"""


class IntentError(Exception):
    """The LLM answered, but never with a valid SearchRequest."""


@dataclass
class IntentResult:
    request: SearchRequest
    model: str
    tokens_in: int
    tokens_out: int


def extract_intent(text: str, llm: LLM) -> IntentResult:
    schema = SearchRequest.model_json_schema()
    prompt = text
    tokens_in = tokens_out = 0

    for _ in range(MAX_ATTEMPTS):
        reply = llm.generate_json(SYSTEM_PROMPT, prompt, schema)
        tokens_in += reply.tokens_in
        tokens_out += reply.tokens_out
        try:
            request = SearchRequest.model_validate_json(reply.text)
            return IntentResult(request, reply.model, tokens_in, tokens_out)
        except ValidationError as error:  # broken JSON, or JSON that breaks our rules
            prompt = REPAIR_PROMPT.format(text=text, answer=reply.text, error=error)

    raise IntentError("Could not understand the request. Please try rewording it.")
