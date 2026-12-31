#!/usr/bin/env bash
set -e

DIR="$(cd "$(dirname "$0")" && pwd)"

echo "Starting Python FastAPI backend on http://127.0.0.1:8000 ..."
"$DIR/backend/.venv/bin/uvicorn" main:app --app-dir "$DIR/backend" --host 127.0.0.1 --port 8000 --reload &
BE_PID=$!

cleanup() {
  echo "Stopping backend ($BE_PID)..."
  kill "$BE_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo "Starting Vue 3 Vite frontend on http://localhost:5173 ..."
cd "$DIR" && npm run dev
