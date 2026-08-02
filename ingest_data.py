import os

from backend.loaders.pdf_loader import PDFLoader
from backend.preprocessing.cleaner import TextCleaner
from backend.preprocessing.semantic_chunker import SemanticChunker
from backend.preprocessing.metadata import MetadataProcessor
from backend.preprocessing.duplicate_remover import DuplicateRemover
from backend.embeddings.embedding_pipeline import EmbeddingPipeline
from backend.vector_store.ingest import ChromaIngestor
from backend.utils.ingestion_tracker import IngestionTracker
from backend.utils.logger import logger


DATA_FOLDER = "data/Subjects"


def get_pdf_files(root_folder):
    """
    Recursively find all PDF files.
    """
    pdf_files = []

    for root, _, files in os.walk(root_folder):

        for file in files:

            if file.lower().endswith(".pdf"):

                pdf_files.append(os.path.join(root, file))

    return pdf_files


def main():

    logger.info("=" * 60)
    logger.info("Starting Knowledge Base Ingestion")
    logger.info("=" * 60)

    pdf_files = get_pdf_files(DATA_FOLDER)

    if not pdf_files:

        logger.warning("No PDF files found.")
        return

    loader = PDFLoader()
    cleaner = TextCleaner()
    chunker = SemanticChunker()
    metadata = MetadataProcessor()
    duplicate = DuplicateRemover()
    embedding = EmbeddingPipeline()
    chroma = ChromaIngestor()
    tracker = IngestionTracker()

    pending_files = tracker.get_paths_to_ingest(pdf_files)

    if not pending_files:
        logger.info("No new or changed PDF files found to ingest.")
        return

    all_documents = []

    # -----------------------------
    # Load PDFs
    # -----------------------------
    for pdf_path, checksum in pending_files:

        logger.info(f"Loading : {pdf_path}")

        docs = loader.load(pdf_path)

        if not docs:
            logger.warning(f"No documents returned for {pdf_path}. Skipping.")
            continue

        docs = cleaner.clean_documents(docs)

        docs = chunker.split_documents(docs)

        docs = metadata.enrich_documents(docs)

        all_documents.extend(docs)

        tracker.mark_ingested(pdf_path, checksum)

    if not all_documents:
        logger.warning("No new document chunks were produced for ingestion.")
        return

    logger.info(f"Total Chunks Before Duplicate Removal : {len(all_documents)}")

    # -----------------------------
    # Remove Duplicate Chunks
    # -----------------------------
    all_documents = duplicate.remove_duplicates(all_documents)

    logger.info(f"Total Chunks After Duplicate Removal : {len(all_documents)}")

    # -----------------------------
    # Generate Embeddings
    # -----------------------------
    chroma_data = embedding.prepare_for_chroma(all_documents)

    # -----------------------------
    # Store in ChromaDB
    # -----------------------------
    chroma.add_documents(chroma_data)

    logger.info("=" * 60)
    logger.info("Knowledge Base Successfully Indexed")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()