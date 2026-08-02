from backend.vector_store.chroma_db import ChromaDBManager
from backend.utils.logger import logger


class ChromaIngestor:

    def __init__(self):

        manager = ChromaDBManager()

        self.collection = manager.get_collection()

    def add_documents(
        self,
        data
    ):

        max_batch_size = 5000
        total = len(data["ids"])

        if total == 0:
            logger.info("No documents to insert into ChromaDB.")
            return

        embeddings = data["embeddings"].tolist()

        for start in range(0, total, max_batch_size):
            end = min(start + max_batch_size, total)
            batch_ids = data["ids"][start:end]
            batch_documents = data["documents"][start:end]
            batch_embeddings = embeddings[start:end]
            batch_metadatas = data["metadatas"][start:end]

            self.collection.add(
                ids=batch_ids,
                documents=batch_documents,
                embeddings=batch_embeddings,
                metadatas=batch_metadatas
            )

            logger.info(
                f"Inserted batch {start // max_batch_size + 1} "
                f"({len(batch_ids)} chunks) into ChromaDB."
            )

        logger.info(
            f"Inserted {total} chunks into ChromaDB total."
        )