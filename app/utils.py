import os, uuid
from pathlib import Path

# Base directory project
BASE_DIR = Path(__file__).resolve().parents[1]

# Folder media
MEDIA_IN = BASE_DIR / "media_in"
MEDIA_OUT = BASE_DIR / "media_out"
MEDIA_IN_PENDING = BASE_DIR / "media_in_pending"

# Pastikan folder ada
os.makedirs(MEDIA_IN, exist_ok=True)
os.makedirs(MEDIA_OUT, exist_ok=True)
os.makedirs(MEDIA_IN_PENDING, exist_ok=True)


def save_upload_file(upload_file, dest_folder=MEDIA_IN):
    """
    Save uploaded file to the specified folder.
    Returns the saved file path as string.
    """
    ext = Path(upload_file.filename).suffix
    fname = f"{uuid.uuid4().hex}{ext}"
    out_path = dest_folder / fname
    with open(out_path, "wb") as f:
        f.write(upload_file.file.read())
    return str(out_path)


def get_media_out_url(filename):
    """
    Generate URL path for serving media_out files (for local dev).
    """
    return f"/media_out/{filename}"
