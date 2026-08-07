from pathlib import Path

from services.ai_service import AIService


class ConstraintExtractor:
    """
    Extracts constraints such as budget, priority,
    preferred language, latency, and provider preferences.
    """

    def __init__(self):
        self.ai_service = AIService()

        prompt_dir = Path(__file__).resolve().parent.parent / "prompts"

        self.system_prompt = (prompt_dir / "system_prompt.txt").read_text(
            encoding="utf-8"
        )

        self.extraction_prompt = (
            prompt_dir / "extraction_prompt.txt"
        ).read_text(
            encoding="utf-8"
        )

    def extract(self, user_request: str) -> dict:
        try:
            prompt = f"""
{self.extraction_prompt}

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

        priority = "balanced"

        if "cheap" in text or "lowest price" in text:
            priority = "price"

        elif "fast" in text or "quick" in text:
            priority = "speed"

        elif "best" in text or "high quality" in text:
            priority = "quality"

        budget = None

        words = text.replace("$", "").split()

        for word in words:
            if word.replace(".", "", 1).isdigit():
                budget = float(word)
                break

        return {
            "budget": budget,
            "priority": priority,
        }