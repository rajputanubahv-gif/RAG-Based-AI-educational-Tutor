from typing import List

from langchain_core.documents import Document

from backend.embeddings.embedding_model import EmbeddingModel
from backend.utils.logger import logger


class EmbeddingPipeline:
    """
    Generates embeddings for LangChain documents.
    """

    def __init__(self):

        self.embedding_model = EmbeddingModel()

    def generate_embeddings(
        self,
        documents: List[Document]
    ):

        embeddings = self.embedding_model.embed_documents(
            documents
        )

        logger.info(
            f"Generated {len(embeddings)} embeddings."
        )

        return embeddings

    def prepare_for_chroma(
        self,
        documents: List[Document]
    ):

        embeddings = self.generate_embeddings(documents)

        texts = [
            doc.page_content
            for doc in documents
        ]

        metadatas = [
            doc.metadata
            for doc in documents
        ]

        ids = [
            metadata["chunk_id"]
            for metadata in metadatas
        ]

        return {
            "ids": ids,
            "documents": texts,
            "embeddings": embeddings,
            "metadatas": metadatas
        }