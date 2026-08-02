import os
import streamlit as st
import concurrent.futures
from concurrent.futures import as_completed

from backend.loaders.pdf_loader import PDFLoader
from backend.preprocessing.cleaner import TextCleaner
from backend.preprocessing.semantic_chunker import SemanticChunker
from backend.preprocessing.metadata import MetadataProcessor
from backend.preprocessing.duplicate_remover import DuplicateRemover
from backend.embeddings.embedding_pipeline import EmbeddingPipeline
from backend.vector_store.ingest import ChromaIngestor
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

    all_documents = []

    # -----------------------------
    # Load PDFs in parallel (I/O + CPU bound steps per file)
    # -----------------------------
    def process_pdf(pdf_path):
        logger.info(f"Loading : {pdf_path}")

        try:
            docs = loader.load(pdf_path)

            docs = cleaner.clean_documents(docs)

            docs = chunker.split_documents(docs)

            docs = metadata.enrich_documents(docs)

            return docs

        except Exception as e:
            logger.error(f"Error processing {pdf_path}: {e}")
            return []

    max_workers = min(8, (os.cpu_count() or 4) * 2)

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_pdf = {executor.submit(process_pdf, pdf): pdf for pdf in pdf_files}

        for future in as_completed(future_to_pdf):
            pdf = future_to_pdf[future]
            try:
                docs = future.result()
                all_documents.extend(docs)
                logger.info(f"Completed {pdf} -> {len(docs)} chunks")
            except Exception as e:
                logger.error(f"Failed {pdf}: {e}")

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


def streamlit_app():
    st.title("Knowledge Base Ingestor")
    st.write("Ingest PDFs from data/Subjects into ChromaDB.")

    if st.button("Run ingestion"):
        with st.spinner("Running ingestion..."):
            main()
            st.success("Ingestion complete")


streamlit_app()