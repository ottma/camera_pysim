#!/bin/bash
# Start the FastAPI web server

cd "$(dirname "$0")"
conda run -n camera_pysim uvicorn app:app --host 0.0.0.0 --port 8000 --reload

