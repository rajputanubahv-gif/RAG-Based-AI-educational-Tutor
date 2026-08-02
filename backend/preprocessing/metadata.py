import hashlib
import os
from typing import List

from langchain_core.documents import Document

from backend.utils.logger import logger


class MetadataProcessor:
    """
    Adds useful metadata to every document chunk.
    """

    def __init__(self):
        pass

    def enrich_documents(self, documents: List[Document]) -> List[Document]:

        enriched_docs = []

        for doc in documents:

            metadata = dict(doc.metadata)

            # -----------------------------
            # Stable Chunk ID based on source and content
            # -----------------------------
            source = metadata.get("source", "")
            content = doc.page_content.strip()
            if content:
                metadata["chunk_id"] = hashlib.md5(
                    f"{source}:::{content}".encode("utf-8")
                ).hexdigest()
            else:
                metadata["chunk_id"] = str(uuid.uuid4())

            # -----------------------------
            # File Name
            # -----------------------------
            source = metadata.get("source", "")

            metadata["file_name"] = os.path.basename(source)

            # -----------------------------
            # Subject
            # -----------------------------
            metadata["subject"] = self.extract_subject(source)

            # -----------------------------
            # Source Type
            # -----------------------------
            metadata["source_type"] = self.detect_source_type(source)

            # -----------------------------
            # Character Count
            # -----------------------------
            metadata["chunk_length"] = len(doc.page_content)

            # -----------------------------
            # Word Count
            # -----------------------------
            metadata["word_count"] = len(doc.page_content.split())

            doc.metadata = metadata

            enriched_docs.append(doc)

        logger.info(f"Metadata added to {len(enriched_docs)} chunks.")

        return enriched_docs

    def detect_source_type(self, source: str) -> str:

        source = source.lower()

        if "wikipedia" in source:
            return "Wikipedia"

        if source.endswith(".pdf"):
            return "PDF"

        if source.endswith(".docx"):
            return "DOCX"

        return "Unknown"

    def extract_subject(self, source: str) -> str:

        folders = source.replace("\\", "/").split("/")

        if "Subjects" in folders:

            index = folders.index("Subjects")

            if index + 1 < len(folders):
                return folders[index + 1]

        return "General"