import json
import re

from backend.llm.gemini_client import GeminiClient


class FlashcardGenerator:

    def __init__(self):
        self.llm = GeminiClient()

    def generate_flashcards(self, subject, topic, num_cards):

        prompt = f"""
Create {num_cards} flashcards.

Subject: {subject}

Topic: {topic}

Return the output as strict JSON with a top-level "flashcards" key whose value is a list of objects.
Each object should contain:
- "question"
- "answer"

Example:
{{
  "flashcards": [
    {{"question": "What is photosynthesis?", "answer": "The process by which plants convert light into energy."}},
    {{"question": "What is an ecosystem?", "answer": "A community of living organisms interacting with their environment."}}
  ]
}}

If you cannot create valid JSON, still respond with the flashcards in question/answer form.
        """

        response_text = self.llm.generate(prompt)

        try:
            data = json.loads(response_text)
            if isinstance(data, dict) and "flashcards" in data:
                return data["flashcards"]
        except Exception:
            # Extract JSON substring and try again
            m = re.search(r"(\{\s*\"flashcards\"[\s\S]*\})", response_text)
            if m:
                try:
                    data = json.loads(m.group(1))
                    if isinstance(data, dict) and "flashcards" in data:
                        return data["flashcards"]
                except Exception:
                    pass

        # Fallback: return raw text so UI can display it
        return response_text