from pathlib import Path

from langchain_community.document_loaders import Docx2txtLoader

from backend.utils.logger import logger


class DocLoader:

    def load_doc(self, path):

        try:

            loader = Docx2txtLoader(path)

            docs = loader.load()

            logger.info(f"Loaded {path}")

            return docs

        except Exception as e:

            logger.error(e)

            return []

    def load_directory(self, folder):

        folder = Path(folder)

        all_docs = []

        for file in folder.rglob("*.docx"):

            docs = self.load_doc(str(file))

            all_docs.extend(docs)

        return all_docs