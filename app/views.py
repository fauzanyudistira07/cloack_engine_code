from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from pathlib import Path
import os

from fastapi.templating import Jinja2Templates
from .utils import MEDIA_OUT

router = APIRouter()

templates = Jinja2Templates(directory="app/templates")


# ============================================================
# HOME PAGE
# ============================================================

@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


# ============================================================
# GALLERY PAGE
# ============================================================

@router.get("/gallery", response_class=HTMLResponse)
async def gallery(request: Request):
    MEDIA_OUT.mkdir(exist_ok=True)

    files = []
    for f in os.listdir(MEDIA_OUT):
        if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            files.append(f)

    files = sorted(files, reverse=True)  # newest first

    return templates.TemplateResponse(
        "gallery.html",
        {
            "request": request,
            "files": files
        }
    )
