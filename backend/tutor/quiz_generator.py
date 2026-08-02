from backend.llm.gemini_client import GeminiClient
from backend.retrieval.retriever import Retriever
import json
import re


class QuizGenerator:

    def __init__(self):

        self.llm = GeminiClient()

    def generate(self, topic):

        prompt = f"""
Generate 5 multiple choice questions.

Topic:

{topic}

Include:

Question
A
B
C
D

Correct Answer
"""

        return self.llm.generate(prompt)

    def generate_quiz(self, subject: str = None, topic: str = None, num_questions: int = 5):
        """Backward-compatible method used by the UI. Builds a prompt from
        subject/topic/num_questions and returns the LLM response as text.
        """

        # Prefer explicit topic if provided, otherwise use subject
        prompt_topic = topic if topic else subject if subject else "General Knowledge"

        prompt = f"""
Generate {num_questions} multiple choice questions on the following topic:

{prompt_topic}

For each question include:
- Question text
- Four options labelled A, B, C, D
- Indicate the correct answer on a separate line like 'Answer: B'

Keep questions clear and suitable for learners.
"""

        # Optionally retrieve context to ground questions
        try:
            retriever = Retriever()
            results = retriever.retrieve(query=prompt_topic, top_k=3, subject=subject)
            context_texts = []

            if isinstance(results, dict) and "documents" in results:
                docs = results.get("documents", [])
                docs = docs[0] if docs and isinstance(docs[0], list) else docs
                for d in docs:
                    context_texts.append(str(d)[:1000])
            elif isinstance(results, list):
                for d in results:
                    if hasattr(d, "page_content"):
                        context_texts.append(d.page_content[:1000])
                    else:
                        context_texts.append(str(d)[:1000])

            context_block = "\n\n---\n\n".join(context_texts)
        except Exception:
            context_block = ""

        full_prompt = f"""
You are an educational content generator. Use the following context to write high-quality multiple-choice questions when relevant.

Context:
{context_block}

Now generate {num_questions} multiple choice questions on the topic: {prompt_topic}.

Return the output as strict JSON with the top-level key "questions" whose value is a list of objects with keys:
- "id" (integer)
- "question" (string)
- "options" (object with keys "A","B","C","D" mapping to option strings)
- "answer" (one of "A","B","C","D")
- optional "explanation" (string)

Example:
{{
  "questions": [
    {{
      "id": 1,
      "question": "What is ...?",
      "options": {{"A": "...", "B": "...", "C": "...", "D": "..."}},
      "answer": "B",
      "explanation": "..."
    }}
  ]
}}

If you cannot use the context, still produce sensible questions. Do not include any extra commentary outside the JSON object.
"""

        response_text = self.llm.generate(full_prompt)

        # Try to parse JSON from response
        try:
            data = json.loads(response_text)
            return data
        except Exception:
            # Attempt to extract JSON substring
            m = re.search(r"(\{\s*\"questions\"[\s\S]*\})", response_text)
            if m:
                try:
                    return json.loads(m.group(1))
                except Exception:
                    pass

        # Fallback: return raw text under a key so UI can show it
        return {"raw": response_text}