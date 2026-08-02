from chromadb import PersistentClient

from backend.utils.config import CHROMA_DB_PATH
from backend.utils.logger import logger


class ChromaDBManager:
    """
    Manages ChromaDB connection and collections.
    """

    def __init__(self):

        self.client = PersistentClient(path="./database/chroma_db")


        logger.info("Connected to ChromaDB.")

    def get_collection(
        self,
        collection_name="advanced_ai_tutor"
    ):

        collection = self.client.get_or_create_collection(
            name=collection_name
        )

        logger.info(f"Collection '{collection_name}' ready.")

        return collection