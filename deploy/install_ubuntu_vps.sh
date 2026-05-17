#!/usr/bin/env bash
set -euo pipefail

APP_NAME="tg-media-downloader-bot"
APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="${PYTHON_BIN:-python3}"
SERVICE_FILE="/etc/systemd/system/${APP_NAME}.service"

if ! command -v sudo >/dev/null 2>&1; then
  echo "sudo is required to install the systemd service."
  exit 1
fi

sudo apt update
sudo apt install -y python3 python3-venv python3-pip ffmpeg

cd "$APP_DIR"

"$PYTHON_BIN" -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if [ ! -f ".env" ]; then
  cp .env.example .env
  echo
  echo "Created .env. Edit it and add BOT_TOKEN before starting the service:"
  echo "nano ${APP_DIR}/.env"
  echo
fi

sudo tee "$SERVICE_FILE" >/dev/null <<SERVICE
[Unit]
Description=TG Media Downloader Bot
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=${APP_DIR}
EnvironmentFile=${APP_DIR}/.env
ExecStart=${APP_DIR}/.venv/bin/python ${APP_DIR}/bot.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
SERVICE

sudo systemctl daemon-reload
sudo systemctl enable "$APP_NAME"

echo "Installed ${APP_NAME}."
echo "After adding BOT_TOKEN to .env, start it with:"
echo "sudo systemctl start ${APP_NAME}"
echo
echo "Check status:"
echo "sudo systemctl status ${APP_NAME}"
echo
echo "Watch logs:"
echo "journalctl -u ${APP_NAME} -f"
