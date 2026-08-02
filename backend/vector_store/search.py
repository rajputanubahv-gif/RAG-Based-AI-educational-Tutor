from backend.embeddings.embedding_model import EmbeddingModel
from backend.vector_store.chroma_db import ChromaDBManager


class ChromaSearcher:

    def __init__(self):

        self.embedding_model = EmbeddingModel()

        manager = ChromaDBManager()

        self.collection = manager.get_collection()

    def similarity_search(
        self,
        query,
        top_k=5
    ,
        subject: str | None = None
    ):

        query_embedding = self.embedding_model.embed_text(query)

        kwargs = {
            "query_embeddings": [query_embedding.tolist()],
            "n_results": top_k
        }

        if subject:
            # filter by metadata field 'subject'
            kwargs["where"] = {"subject": subject}

        results = self.collection.query(**kwargs)

        return results