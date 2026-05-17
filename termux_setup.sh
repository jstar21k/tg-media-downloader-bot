#!/data/data/com.termux/files/usr/bin/bash
set -e

pkg update -y
pkg install -y python ffmpeg

cd "$(dirname "$0")"

python -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if [ ! -f ".env" ]; then
  cp .env.example .env
fi

echo "Setup complete."
echo "Edit .env and add BOT_TOKEN, then run: bash start_termux.sh"
