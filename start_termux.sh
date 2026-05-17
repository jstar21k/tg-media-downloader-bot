#!/data/data/com.termux/files/usr/bin/bash
set -e

cd "$(dirname "$0")"

if [ -d ".venv" ]; then
  . .venv/bin/activate
fi

python bot.py
