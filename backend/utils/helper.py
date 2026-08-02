import os

def ensure_directory(path):
    """
    Create a directory if it does not already exist.
    """
    if not os.path.exists(path):
        os.makedirs(path)


def get_pdf_files(folder):
    """
    Return all PDF file paths in a folder.
    """
    pdf_files = []

    for root, _, files in os.walk(folder):
        for file in files:
            if file.lower().endswith(".pdf"):
                pdf_files.append(os.path.join(root, file))

    return pdf_files