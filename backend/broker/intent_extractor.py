from pathlib import Path

from services.ai_service import AIService


class IntentExtractor:
    """
    Extracts structured intent from a natural language request.
    Falls back to rule-based extraction if the AI service fails.
    """

    def __init__(self):
        self.ai_service = AIService()

        prompt_dir = Path(__file__).resolve().parent.parent / "prompts"

        self.system_prompt = (prompt_dir / "system_prompt.txt").read_text(
            encoding="utf-8"
        )

        self.intent_prompt = (prompt_dir / "intent_prompt.txt").read_text(
            encoding="utf-8"
        )

    def extract(self, user_request: str) -> dict:
        try:
            prompt = f"""
{self.intent_prompt}

User Request:
{user_request}
"""

            return self.ai_service.generate_json(
                self.system_prompt,
                prompt,
            )

        except Exception:
            return self._fallback(user_request)

    def _fallback(self, text: str) -> dict:
        text = text.lower()

        task = "unknown"
        input_type = "text"
        language = None

        if "translate" in text:
            task = "translation"

        elif "summarize" in text or "summary" in text:
            task = "summarization"

        elif "ocr" in text:
            task = "ocr"

        if "pdf" in text:
            input_type = "pdf"

        elif "image" in text:
            input_type = "image"

        languages = [
            "english",
            "french",
            "german",
            "spanish",
            "hindi",
            "telugu",
            "tamil",
        ]

        for lang in languages:
            if lang in text:
                language = lang.title()
                break

        return {
            "task": task,
            "input_type": input_type,
            "output_type": "text",
            "language": language,
            "budget": None,
            "priority": "balanced",
        }