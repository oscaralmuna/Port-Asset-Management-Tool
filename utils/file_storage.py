"""
file_storage.py
----------------
Helper functions for saving and browsing uploaded files (documents and
inspection reports), organized in folders by Site and Asset Type:

    <base_dir>/<Site>/<Asset_Type>/<filename>

Both the Documentation tab and the Inspection Reports tab in app.py use
these same functions - they only differ in which base folder they store
files under ("documents" vs "inspection_reports").
"""

import os
import re
import datetime

# File types accepted for upload: images, PDFs, Word docs, Excel sheets.
ALLOWED_EXTENSIONS = ["png", "jpg", "jpeg", "pdf", "doc", "docx", "xls", "xlsx"]


def slugify(text: str) -> str:
    """
    Turn a label like "Container Terminal A" into a safe folder name
    like "Container_Terminal_A" (letters, numbers, - and _ only).
    """
    text = text.strip().replace(" ", "_")
    return re.sub(r"[^A-Za-z0-9_-]", "", text)


def get_repository_folder(base_dir: str, site: str, asset_type: str) -> str:
    """Build (and create if needed) the folder path for a Site + Asset Type."""
    folder = os.path.join(base_dir, slugify(site), slugify(asset_type))
    os.makedirs(folder, exist_ok=True)
    return folder


def save_uploaded_file(base_dir: str, site: str, asset_type: str, uploaded_file) -> str:
    """
    Save a file coming from st.file_uploader into the right folder.

    If a file with the same name already exists there, a number is added
    to the new filename so nothing gets overwritten by accident.
    """
    folder = get_repository_folder(base_dir, site, asset_type)

    name, ext = os.path.splitext(uploaded_file.name)
    destination = os.path.join(folder, uploaded_file.name)

    counter = 1
    while os.path.exists(destination):
        destination = os.path.join(folder, f"{name}_{counter}{ext}")
        counter += 1

    with open(destination, "wb") as f:
        f.write(uploaded_file.getbuffer())

    return destination


def list_files(base_dir: str, site: str, asset_type: str) -> list:
    """
    List all files stored for a given Site + Asset Type, newest first.
    Each entry is a dict with the file's name, path, size (KB), and the
    date it was last modified.
    """
    folder = get_repository_folder(base_dir, site, asset_type)

    files = []
    for filename in os.listdir(folder):
        if filename.startswith("."):
            continue
        path = os.path.join(folder, filename)
        if os.path.isfile(path):
            files.append(
                {
                    "name": filename,
                    "path": path,
                    "size_kb": round(os.path.getsize(path) / 1024, 1),
                    "modified": datetime.datetime.fromtimestamp(os.path.getmtime(path)),
                }
            )

    files.sort(key=lambda f: f["modified"], reverse=True)
    return files


def delete_file(path: str) -> None:
    """Delete a stored file."""
    if os.path.exists(path):
        os.remove(path)
