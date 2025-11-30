from fastapi import APIRouter, UploadFile, File
from fastapi.responses import RedirectResponse
from pathlib import Path
import shutil
import uuid

from .cloak_engine import protect_normal, protect_ultra
from .utils import MEDIA_IN_PENDING, MEDIA_OUT

router = APIRouter()


# ============================================================
# SAVE UPLOADED FILE
# ============================================================

def save_upload(file: UploadFile) -> str:
    """Save uploaded file into MEDIA_IN_PENDING -> return path."""
    ext = Path(file.filename).suffix.lower()

    if ext not in [".jpg", ".jpeg", ".png", ".webp"]:
        raise ValueError("Unsupported file type")

    # generate unique filename
    newname = f"{uuid.uuid4().hex}{ext}"
    outpath = MEDIA_IN_PENDING / newname
    MEDIA_IN_PENDING.mkdir(parents=True, exist_ok=True)

    with open(outpath, "wb") as f:
        shutil.copyfileobj(file.file, f)

    return str(outpath)


# ============================================================
# NORMAL PROTECT ENDPOINT
# ============================================================

@router.post("/upload_normal")
async def upload_normal(file: UploadFile = File(...)):
    try:
        saved = save_upload(file)
        result = protect_normal(saved, epsilon=0.02, iterations=40)

        return RedirectResponse(url="/gallery", status_code=303)
    except Exception as e:
        print("Normal Protect Error:", e)
        return RedirectResponse(url="/?error=1", status_code=303)


# ============================================================
# ULTRA MODE PROTECT ENDPOINT
# ============================================================

@router.post("/upload_ultra")
async def upload_ultra(file: UploadFile = File(...)):
    try:
        saved = save_upload(file)
        result = protect_ultra(saved, iterations=10)

        return RedirectResponse(url="/gallery", status_code=303)
    except Exception as e:
        print("ULTRA Protect Error:", e)
        return RedirectResponse(url="/?error=1", status_code=303)
