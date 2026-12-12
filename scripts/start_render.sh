#!/usr/bin/env bash
set -e

mkdir -p /tmp/qdrant_storage

echo "[1/3] Starting embedded Qdrant on 127.0.0.1:6333..."
QDRANT__STORAGE__STORAGE_PATH=/tmp/qdrant_storage \
QDRANT__SERVICE__HOST=127.0.0.1 \
QDRANT__SERVICE__HTTP_PORT=6333 \
/usr/local/bin/qdrant &

for i in $(seq 1 30); do
  if curl -sf http://127.0.0.1:6333/collections > /dev/null; then
    break
  fi
  sleep 1
done

echo "[2/3] Restoring 1,570 Qdrant vectors..."
python scripts/restore_qdrant.py

echo "[3/3] Starting FastAPI on 0.0.0.0:${PORT:-8000}..."
exec python -m uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}" --workers 1
