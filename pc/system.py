import os
from pathlib import Path


def open_file_explorer():
    try:
        os.startfile("explorer.exe")
        return "Opening File Explorer."
    except Exception as error:
        return f"I couldn't open File Explorer: {error}"


def get_home_folder():
    return Path.home()


def open_home_folder():
    try:
        os.startfile(str(get_home_folder()))
        return "Opening your home folder."
    except Exception as error:
        return f"I couldn't open your home folder: {error}"


def open_downloads_folder():
    downloads = Path.home() / "Downloads"

    try:
        downloads.mkdir(exist_ok=True)
        os.startfile(str(downloads))
        return "Opening your Downloads folder."
    except Exception as error:
        return f"I couldn't open Downloads: {error}"


def open_documents_folder():
    documents = Path.home() / "Documents"

    try:
        documents.mkdir(exist_ok=True)
        os.startfile(str(documents))
        return "Opening your Documents folder."
    except Exception as error:
        return f"I couldn't open Documents: {error}"