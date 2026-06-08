#!/data/data/com.termux/files/usr/bin/bash
set -e

pkg update -y
pkg install -y python ffmpeg tmux

cd "$(dirname "$0")"

python -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if [ ! -f ".env" ]; then
  cp .env.example .env
fi

if grep -q "replace_with_your_telegram_bot_token" .env || ! grep -q "^BOT_TOKEN=.*[^[:space:]]" .env; then
  echo
  echo "Paste your Telegram bot token from BotFather."
  read -r -p "BOT_TOKEN: " BOT_TOKEN
  python - "$BOT_TOKEN" <<'PY'
from pathlib import Path
import sys

token = sys.argv[1].strip()
env_path = Path(".env")
lines = env_path.read_text().splitlines()
updated = False
for index, line in enumerate(lines):
    if line.startswith("BOT_TOKEN="):
        lines[index] = f"BOT_TOKEN={token}"
        updated = True
        break
if not updated:
    lines.insert(0, f"BOT_TOKEN={token}")
env_path.write_text("\n".join(lines) + "\n")
PY
fi

echo "Setup complete."
echo
echo "Run in foreground:"
echo "bash start_termux.sh"
echo
echo "Run in background with tmux:"
echo "tmux new -s tgdl 'bash start_termux.sh'"
