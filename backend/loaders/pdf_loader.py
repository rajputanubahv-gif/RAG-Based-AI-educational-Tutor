from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader

from backend.utils.logger import logger


class PDFLoader:

    def __init__(self):
        self.documents = []

    def load_pdf(self, pdf_path):
        """
        Load a single PDF.
        """

        try:
            loader = PyPDFLoader(pdf_path)

            docs = loader.load()

            logger.info(f"Loaded {pdf_path}")

            return docs

        except Exception as e:

            logger.error(f"Error loading {pdf_path}: {e}")

            return []

    def load_directory(self, folder_path):
        """
        Load all PDFs recursively.
        """

        folder = Path(folder_path)

        pdf_files = folder.rglob("*.pdf")

        all_docs = []

        for pdf in pdf_files:

            docs = self.load_pdf(str(pdf))

            all_docs.extend(docs)

        logger.info(f"Total PDF pages loaded : {len(all_docs)}")

        return all_docs

    # Backwards-compatible alias
    def load(self, pdf_path):
        """
        Compatibility wrapper for loaders expecting `.load()`.
        """
        return self.load_pdf(pdf_path)