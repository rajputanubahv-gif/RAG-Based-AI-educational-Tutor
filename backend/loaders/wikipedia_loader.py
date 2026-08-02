from langchain_community.document_loaders import WikipediaLoader

from backend.utils.logger import logger


class WikiLoader:

    def load_article(self, topic):

        try:

            loader = WikipediaLoader(
                query=topic,
                load_max_docs=3
            )

            docs = loader.load()

            logger.info(f"Wikipedia article loaded : {topic}")

            return docs

        except Exception as e:

            logger.error(e)

            return []