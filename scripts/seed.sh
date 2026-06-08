#!/usr/bin/env bash
# Peuple la base avec le jeu de démo (idempotent).
# Présuppose que le backend tourne sur localhost:8000.

set -euo pipefail

USERNAME="${1:-parent}"
PASSWORD="${2:-change-me}"
URL="${URL:-http://localhost:8000/api/admin/seed}"

curl -s -u "$USERNAME:$PASSWORD" -X POST "$URL" | python3 -m json.tool
