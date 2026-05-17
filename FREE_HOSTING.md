# Free Ways To Run This Bot

This bot does not need Railway.

## Option 1: Run On Your Windows PC

Free and easiest for testing. The bot works while your PC is on and `bot.py` is running.

If your laptop is off, this option will not work.

```powershell
cd "C:\Users\abhay\Downloads\tg-media-downloader-bot"
Copy-Item .env.example .env
notepad .env
python -m pip install -r requirements.txt
python bot.py
```

## Option 2: Run On Android With Termux

Free, but your phone must stay on and connected to the internet.

In Termux:

```bash
pkg update -y
pkg install -y python ffmpeg git
cd /sdcard/Download/tg-media-downloader-bot
bash termux_setup.sh
nano .env
bash start_termux.sh
```

To keep it running after closing Termux, install `tmux`:

```bash
pkg install -y tmux
tmux new -s tgdl
bash start_termux.sh
```

Detach with `CTRL+b`, then `d`.
Open again with:

```bash
tmux attach -t tgdl
```

## Option 3: Oracle Cloud Always Free VM

This is a real free VPS option from Oracle Cloud Always Free. It may require card verification, but there is a free tier.

This is the best free option if your laptop must be off and the bot still needs to run 24/7.

On the VM:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip ffmpeg git
git clone YOUR_REPO_URL tg-media-downloader-bot
cd tg-media-downloader-bot
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
nano .env
python bot.py
```

For auto-start and 24/7 running, use [deploy/ubuntu_vps.md](deploy/ubuntu_vps.md).

## Not Recommended For This Bot

- Railway: you said not to use it.
- Render free web service: free services can sleep, which is bad for a Telegram bot that should answer anytime.
- Fly.io: no longer a real free-tier choice for new always-on use.

## Important

- Free hosts may sleep, stop, or require manual restarts.
- Instagram/Facebook often block datacenter IPs, so Termux/home internet may work better than some free VPS providers.
- Use cookies only for accounts and content you are allowed to access.
