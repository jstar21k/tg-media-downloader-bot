# Ubuntu VPS Deployment

Use this for Oracle Cloud Always Free, or any normal Ubuntu VPS.

## Recommended Free VPS

Use Oracle Cloud Always Free if you want the bot to keep working while your laptop is off.

The bot runs as a `systemd` service, so it automatically starts after the VPS reboots.

## Setup

SSH into your VPS, then run:

```bash
sudo apt update
sudo apt install -y git
git clone YOUR_GITHUB_REPO_URL tg-media-downloader-bot
cd tg-media-downloader-bot
bash deploy/install_ubuntu_vps.sh
nano .env
sudo systemctl start tg-media-downloader-bot
```

Add your Telegram bot token in `.env`:

```env
BOT_TOKEN=123456:your_token_here
SEND_AS_DOCUMENT=true
```

## Commands

Check if the bot is running:

```bash
sudo systemctl status tg-media-downloader-bot
```

Watch logs:

```bash
journalctl -u tg-media-downloader-bot -f
```

Restart after editing `.env`:

```bash
sudo systemctl restart tg-media-downloader-bot
```

Stop:

```bash
sudo systemctl stop tg-media-downloader-bot
```
