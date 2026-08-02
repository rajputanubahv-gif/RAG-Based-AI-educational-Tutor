from backend.vector_store.search import ChromaSearcher


class Retriever:
    """
    Retrieves relevant document chunks from ChromaDB.
    """

    def __init__(self):

        self.searcher = ChromaSearcher()

    def retrieve(
        self,
        query: str,
        top_k: int = 5
        ,
        subject: str | None = None
    ):

        results = self.searcher.similarity_search(
            query=query,
            top_k=top_k,
            subject=subject
        )

        return results