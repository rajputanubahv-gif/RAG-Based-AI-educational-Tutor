class PromptBuilder:

    def build_prompt(
        self,
        question: str,
        context: str
    ):

        prompt = f"""
You are an Advanced AI Tutor.

Answer ONLY using the provided context.

If the answer is not present in the context,
say:

"I could not find this information in the knowledge base."

------------------------------------

Context:

{context}

------------------------------------

Question:

{question}

------------------------------------

Answer:
"""

        return prompt