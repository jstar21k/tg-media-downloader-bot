# Oracle Cloud Always Free Setup

Use this when you want the bot to keep working while your laptop is off.

## 1. Create A Free VM

Create an Oracle Cloud Always Free Ubuntu VM.

## 2. Install Python And FFmpeg

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip ffmpeg
```

## 3. Clone Your Repo

```bash
cd /home/ubuntu
git clone YOUR_GITHUB_REPO_URL tg-media-downloader-bot
cd tg-media-downloader-bot
```

## 4. Install Bot Dependencies

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
nano .env
```

Add your `BOT_TOKEN` in `.env`.

## 5. Run Once For Testing

```bash
. .venv/bin/activate
python bot.py
```

Stop with `CTRL+C` after testing.

## 6. Keep It Running With systemd

```bash
sudo cp deploy/systemd/tg-media-downloader-bot.service /etc/systemd/system/tg-media-downloader-bot.service
sudo systemctl daemon-reload
sudo systemctl enable tg-media-downloader-bot
sudo systemctl start tg-media-downloader-bot
sudo systemctl status tg-media-downloader-bot
```

View logs:

```bash
journalctl -u tg-media-downloader-bot -f
```
