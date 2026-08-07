import json

from groq import Groq

from config import settings


class AIService:
    """Service responsible for interacting with the Groq API."""

    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = settings.GROQ_MODEL

    def generate_text(self, system_prompt: str, user_prompt: str) -> str:
        """
        Generate plain text using the Groq API.
        """

        response = self.client.chat.completions.create(
            model=self.model,
            temperature=0,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
        )

        return response.choices[0].message.content

    def generate_json(self, system_prompt: str, user_prompt: str) -> dict:
        """
        Generate structured JSON using the Groq API.
        """

        response = self.client.chat.completions.create(
            model=self.model,
            temperature=0,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
        )

        content = response.choices[0].message.content

        return json.loads(content)