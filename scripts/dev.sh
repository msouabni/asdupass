#!/usr/bin/env bash
# Lance backend (uvicorn) et frontend (vite) en mode dev.
# Quitter avec Ctrl+C — les deux process sont terminés ensemble.

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "▶ backend on :8000"
(cd backend && uvicorn app.main:app --reload --port 8000) &
BACK_PID=$!

echo "▶ frontend on :5173"
(cd frontend && npm run dev) &
FRONT_PID=$!

trap "kill $BACK_PID $FRONT_PID 2>/dev/null || true" EXIT INT TERM

wait
