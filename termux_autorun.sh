#!/data/data/com.termux/files/usr/bin/bash
set -e

cd "$(dirname "$0")"
bash termux_setup.sh
tmux new -d -s tgdl 'bash start_termux.sh' || tmux new -d -s tgdl2 'bash start_termux.sh'

echo "Bot started in tmux."
echo "View it with: tmux attach -t tgdl"
