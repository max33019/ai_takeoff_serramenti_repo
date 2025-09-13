#!/usr/bin/env bash
set -euo pipefail

# ===== Configurazione =====
APP_DIR=${APP_DIR:-/srv/ai_takeoff_serramenti}
IMAGE_NAME=${IMAGE_NAME:-ai-takeoff-serramenti}
CONTAINER_NAME=${CONTAINER_NAME:-ai-takeoff-serramenti}
UI_PORT=${UI_PORT:-8501}
GIT_URL=${GIT_URL:-}         # opzionale, se vuoi clonare una repo invece di copiare i file
PYTHON_VER=${PYTHON_VER:-3.11}

echo ">>> Deploy in ${APP_DIR}"

# ===== Preparazione directory =====
sudo mkdir -p "${APP_DIR}"
sudo chown -R $USER:$USER "${APP_DIR}"

if [[ -n "${GIT_URL}" ]]; then
  echo ">>> Clono repo ${GIT_URL}"
  if [[ -d "${APP_DIR}/.git" ]]; then
    git -C "${APP_DIR}" pull --rebase
  else
    git clone "${GIT_URL}" "${APP_DIR}"
  fi
else
  echo ">>> Copio file progetto nella destinazione"
  rsync -a --delete --exclude ops/ . "${APP_DIR}/"
fi

cd "${APP_DIR}"

# ===== Build immagine Docker =====
echo ">>> Build Docker image: ${IMAGE_NAME}"
docker build -t "${IMAGE_NAME}:latest" .

# ===== Crea network opzionale =====
docker network inspect takeoff_net >/dev/null 2>&1 || docker network create takeoff_net

# ===== Avvio container (systemd gestirà il servizio in produzione) =====
echo ">>> Avvio container di test (CTRL+C per fermare)"
echo ">>> Porta UI: http://localhost:${UI_PORT}"
docker run --rm -it --name "${CONTAINER_NAME}" \
  --network takeoff_net \
  -p ${UI_PORT}:8501 \
  -v "${APP_DIR}:/app" \
  -e PYTHONUNBUFFERED=1 \
  "${IMAGE_NAME}:latest"
