from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from .views import router as views_router
from .api import router as api_router
from .db import engine, Base
import os

app = FastAPI(title="AI Cloak Full (Python)")

# ============================================================
# DATABASE INIT (optional)
# ============================================================
Base.metadata.create_all(bind=engine)

# ============================================================
# ROUTERS
# ============================================================
app.include_router(views_router)
app.include_router(api_router)

# ============================================================
# STATIC FILES
# ============================================================
app.mount("/media_out", StaticFiles(directory="media_out"), name="media_out")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# ============================================================
# HEALTH CHECK
# ============================================================
@app.get("/health")
def health():
    return {"status": "ok"}
