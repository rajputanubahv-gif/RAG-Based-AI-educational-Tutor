from sentence_transformers import SentenceTransformer
import time

from backend.utils.config import EMBEDDING_MODEL, EMBEDDING_BATCH_SIZE
from backend.utils.logger import logger


class EmbeddingModel:
    """
    Loads and manages the embedding model.
    """

    def __init__(self):

        logger.info(f"Loading embedding model: {EMBEDDING_MODEL}")

        self.model = SentenceTransformer(EMBEDDING_MODEL)

        logger.info("Embedding model loaded successfully.")

    def embed_text(self, text: str):

        return self.model.encode(
            text,
            convert_to_numpy=True
        )

    def embed_documents(self, documents):

        texts = [
            doc.page_content
            for doc in documents
        ]

        start = time.time()

        # Use configured batch size and disable the progress bar for faster throughput
        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            show_progress_bar=False,
            batch_size=EMBEDDING_BATCH_SIZE
        )

        elapsed = time.time() - start

        logger.info(f"Generated {len(embeddings)} embeddings in {elapsed:.2f}s (batch_size={EMBEDDING_BATCH_SIZE}).")

        return embeddings