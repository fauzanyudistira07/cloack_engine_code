@echo off
set PYTHONPATH=%~dp0app
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
