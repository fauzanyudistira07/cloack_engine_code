#!/bin/bash
export PYTHONPATH=$(pwd)/app
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
