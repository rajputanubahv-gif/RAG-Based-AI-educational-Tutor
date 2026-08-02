from backend.llm.gemini_client import GeminiClient


class AnswerEvaluator:

    def __init__(self):

        self.llm = GeminiClient()

    def evaluate(
        self,
        question,
        answer
    ):

        prompt = f"""
Question:

{question}

Student Answer:

{answer}

Evaluate:

1. Score out of 10

2. Strengths

3. Mistakes

4. Correct Answer

5. Suggestions
"""

        return self.llm.generate(prompt)