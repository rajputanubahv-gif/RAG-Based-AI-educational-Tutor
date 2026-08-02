class ContextBuilder:
    """
    Converts retrieved chunks into
    context for the LLM.
    """

    def build_context(self, results):

        documents = results["documents"][0]

        metadatas = results["metadatas"][0]

        context = []

        for document, metadata in zip(
            documents,
            metadatas
        ):

            source = metadata.get(
                "file_name",
                "Unknown"
            )

            page = metadata.get(
                "page",
                "N/A"
            )

            subject = metadata.get(
                "subject",
                "General"
            )

            chunk = (
                f"Subject: {subject}\n"
                f"Source: {source}\n"
                f"Page: {page}\n\n"
                f"{document}"
            )

            context.append(chunk)

        return "\n\n-----------------------------\n\n".join(
            context
        )