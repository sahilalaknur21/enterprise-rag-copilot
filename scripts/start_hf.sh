#!/usr/bin/env bash
set -e

mkdir -p /home/user/qdrant_storage /home/user/.cache/huggingface

echo "[1/4] Starting embedded Qdrant on 127.0.0.1:6333..."
QDRANT__STORAGE__STORAGE_PATH=/home/user/qdrant_storage \
QDRANT__SERVICE__HOST=127.0.0.1 \
QDRANT__SERVICE__HTTP_PORT=6333 \
/usr/local/bin/qdrant &

for i in $(seq 1 30); do
  if curl -sf http://127.0.0.1:6333/collections > /dev/null; then
    break
  fi
  sleep 1
done

echo "[2/4] Restoring Qdrant vectors..."
python scripts/restore_qdrant.py

echo "[3/4] Starting FastAPI gateway on 127.0.0.1:8000..."
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1 &

for i in $(seq 1 60); do
  if curl -sf http://127.0.0.1:8000/admin/health > /dev/null; then
    break
  fi
  sleep 2
done

echo "[4/4] Launching Streamlit UI on 0.0.0.0:7860..."
exec python -m streamlit run scripts/streamlit_app.py \
  --server.port 7860 \
  --server.address 0.0.0.0 \
  --server.headless true \
  --browser.gatherUsageStats false
