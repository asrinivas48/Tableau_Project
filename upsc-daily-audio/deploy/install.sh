#!/usr/bin/env bash
set -euo pipefail

APP_DIR="${APP_DIR:-/opt/upsc-daily-audio}"
PYTHON_BIN="${PYTHON_BIN:-python3}"

echo "Installing UPSC Daily Audio service into ${APP_DIR}"

sudo mkdir -p "${APP_DIR}"
sudo rsync -a --delete ./ "${APP_DIR}/" \
  --exclude '.venv' \
  --exclude 'output' \
  --exclude '.env'

cd "${APP_DIR}"
${PYTHON_BIN} -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

if [[ ! -f .env ]]; then
  cp .env.example .env
  echo "Created ${APP_DIR}/.env from template. Edit it before enabling cron."
fi

CRON_LINE='30 6 * * * cd /opt/upsc-daily-audio && /opt/upsc-daily-audio/.venv/bin/python -m src.main >> /opt/upsc-daily-audio/output/cron.log 2>&1'
( crontab -l 2>/dev/null | grep -v 'upsc-daily-audio' || true; echo "${CRON_LINE}" ) | crontab -

mkdir -p output
echo "Installed. Daily run scheduled for 06:30 server local time."
echo "Test once with: cd ${APP_DIR} && source .venv/bin/activate && python -m src.main"
