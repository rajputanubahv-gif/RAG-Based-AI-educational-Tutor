import re
from typing import List
from langchain_core.documents import Document

from backend.utils.logger import logger


class TextCleaner:
    """
    Cleans extracted text from PDFs, DOCX, and Wikipedia
    while preserving document metadata.
    """

    def __init__(self):
        pass

    def clean_text(self, text: str) -> str:
        """
        Clean a single text string.
        """

        if not text:
            return ""

        # Remove multiple spaces
        text = re.sub(r"[ \t]+", " ", text)

        # Remove multiple blank lines
        text = re.sub(r"\n{2,}", "\n", text)

        # Remove page numbers like "Page 12"
        text = re.sub(r"Page\s+\d+", "", text, flags=re.IGNORECASE)

        # Remove standalone numbers
        text = re.sub(r"^\d+\s*$", "", text, flags=re.MULTILINE)

        # Remove repeated underscores
        text = re.sub(r"_+", "", text)

        # Remove repeated hyphens
        text = re.sub(r"-{3,}", "", text)

        # Remove repeated dots
        text = re.sub(r"\.{3,}", "...", text)

        # Strip leading/trailing whitespace
        text = text.strip()

        return text

    def clean_documents(self, documents: List[Document]) -> List[Document]:
        """
        Clean all LangChain Document objects.
        """

        cleaned_docs = []

        for doc in documents:

            cleaned_text = self.clean_text(doc.page_content)

            cleaned_doc = Document(
                page_content=cleaned_text,
                metadata=doc.metadata
            )

            cleaned_docs.append(cleaned_doc)

        logger.info(f"Cleaned {len(cleaned_docs)} documents.")

        return cleaned_docs