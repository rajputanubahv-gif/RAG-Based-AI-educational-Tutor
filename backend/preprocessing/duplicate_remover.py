from typing import List
import hashlib

from langchain_core.documents import Document

from backend.utils.logger import logger


class DuplicateRemover:
    """
    Removes duplicate document chunks based on
    the content hash.
    """

    def __init__(self):
        pass

    def remove_duplicates(
        self,
        documents: List[Document]
    ) -> List[Document]:

        unique_documents = []
        seen_hashes = set()

        for doc in documents:

            content = doc.page_content.strip()

            if not content:
                continue

            content_hash = hashlib.md5(
                content.encode("utf-8")
            ).hexdigest()

            if content_hash not in seen_hashes:

                seen_hashes.add(content_hash)
                unique_documents.append(doc)

        removed = len(documents) - len(unique_documents)

        logger.info(
            f"Removed {removed} duplicate chunks."
        )

        logger.info(
            f"Remaining chunks: {len(unique_documents)}"
        )

        return unique_documents