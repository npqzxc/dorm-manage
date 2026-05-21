#!/bin/bash
set -e

echo "Starting Nginx..."
nginx

echo "Starting backend..."
cd /app/backend
uvicorn app.main:app --host 0.0.0.0 --port 8000
