from backend.retrieval.retriever import Retriever
from backend.retrieval.reranker import Reranker
from backend.retrieval.context_builder import ContextBuilder

from backend.llm.prompt_builder import PromptBuilder
from backend.llm.gemini_client import GeminiClient


class ResponseGenerator:

    def __init__(self):

        self.retriever = Retriever()

        self.reranker = Reranker()

        self.builder = ContextBuilder()

        self.prompt_builder = PromptBuilder()

        self.llm = GeminiClient()

    def answer(
        self,
        question
    ):
        # Backwards-compatible wrapper
        return self.generate(question)

    def generate(self, question, documents=None, model=None):
        """Generate an answer for `question` using optional `documents`.

        `documents` may be:
          - None (will run retrieval)
          - Chroma-style dict with keys 'documents' and 'metadatas'
          - list of LangChain `Document` objects
          - list of (text, metadata) tuples or plain strings
        """

        # Prepare results structure
        if documents is None:
            results = self.retriever.retrieve(question)
        else:
            if isinstance(documents, dict) and "documents" in documents:
                results = documents
            else:
                texts = []
                metadatas = []

                for d in documents:
                    if hasattr(d, "page_content") and hasattr(d, "metadata"):
                        texts.append(d.page_content)
                        metadatas.append(d.metadata)
                    elif isinstance(d, dict):
                        texts.append(d.get("page_content", str(d)))
                        metadatas.append(d.get("metadata", {}))
                    elif isinstance(d, (list, tuple)) and len(d) >= 2:
                        texts.append(str(d[0]))
                        metadatas.append(d[1] if isinstance(d[1], dict) else {})
                    else:
                        texts.append(str(d))
                        metadatas.append({})

                results = {
                    "documents": [texts],
                    "metadatas": [metadatas]
                }

        # Rerank (currently passthrough)
        results = self.reranker.rerank(results)

        # Build context and prompt
        context = self.builder.build_context(results)

        prompt = self.prompt_builder.build_prompt(question, context)

        # Call LLM
        answer = self.llm.generate(prompt)

        return answer