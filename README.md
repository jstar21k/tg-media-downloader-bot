# TG Media Downloader Bot

A Telegram bot that downloads Instagram and Facebook posts, reels, and videos from a link, then sends the media back in chat.

Use this only for content you own, have permission to download, or are otherwise allowed to save.

## Features

- Instagram post/reel/video link support through `yt-dlp`
- Facebook video/reel/watch link support through `yt-dlp`
- Optional `cookies.txt` support for login-required links
- Sends downloaded videos/images as Telegram document files by default
- File size protection for Telegram upload limits
- Carousel/post playlist limit so one link does not spam the chat
- No Railway needed

## Setup

1. Create a Telegram bot with [@BotFather](https://t.me/BotFather) and copy the bot token.
2. Install Python 3.10+.
3. Install dependencies:

```powershell
cd "C:\Users\abhay\Downloads\tg-media-downloader-bot"
python -m pip install -r requirements.txt
```

4. Copy `.env.example` to `.env` and paste your bot token:

```powershell
Copy-Item .env.example .env
notepad .env
```

5. Run the bot:

```powershell
python bot.py
```

You can also double-click `run_bot.bat` on Windows.

## Android Termux Quick Start

Copy this project to your phone, then in Termux:

```bash
cd /sdcard/Download/tg-media-downloader-bot
bash termux_autorun.sh
```

The script installs packages, asks for your BotFather token, and starts the bot inside `tmux`.

## Free Hosting

See [FREE_HOSTING.md](FREE_HOSTING.md).

Good free options:

- Windows PC: free, works while your PC is on.
- Android Termux: free, works while your phone is online.
- Oracle Cloud Always Free VM: free VPS option, but may require card verification.

If your laptop is off, the bot must run on Termux or a cloud VM. A Telegram bot cannot reply while the machine running `bot.py` is powered off.

For VPS deployment, use [deploy/ubuntu_vps.md](deploy/ubuntu_vps.md). This works for Oracle Cloud Always Free and most Ubuntu VPS providers.

## Cookies For Instagram/Facebook

Some Instagram/Facebook links need login cookies. Export cookies from your browser as `cookies.txt`, then set:

```env
YTDLP_COOKIES_FILE=C:\Users\abhay\Downloads\cookies.txt
```

Public posts and reels often work without cookies. Private or login-required links only work when your cookies have access to them.

## Quality

The default format avoids requiring FFmpeg:

```env
YTDLP_FORMAT=best[ext=mp4]/best
```

For best quality, install FFmpeg and use:

```env
YTDLP_FORMAT=bv*+ba/b
```

## Send As Document

By default the bot sends downloaded videos/images as document files:

```env
SEND_AS_DOCUMENT=true
```

Set it to `false` if you want Telegram video previews for videos.
