import asyncio
import logging
import os
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable
from urllib.parse import urlparse

from dotenv import load_dotenv
from telegram import Update
from telegram.constants import ChatAction
from telegram.error import TelegramError
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError


URL_RE = re.compile(r"https?://[^\s<>()\"']+", re.IGNORECASE)
SUPPORTED_HOSTS = (
    "instagram.com",
    "facebook.com",
    "fb.watch",
)
VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm"}


@dataclass(frozen=True)
class Settings:
    bot_token: str
    cookies_file: Path | None
    max_upload_mb: int
    max_items_per_link: int
    ytdlp_format: str
    send_as_document: bool

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv()

        token = os.getenv("BOT_TOKEN", "").strip()
        if not token:
            raise RuntimeError("BOT_TOKEN is missing. Add it to .env first.")

        cookies_value = os.getenv("YTDLP_COOKIES_FILE", "").strip()
        cookies_file = Path(cookies_value).expanduser() if cookies_value else None
        if cookies_file and not cookies_file.exists():
            raise RuntimeError(f"YTDLP_COOKIES_FILE does not exist: {cookies_file}")

        return cls(
            bot_token=token,
            cookies_file=cookies_file,
            max_upload_mb=int(os.getenv("TELEGRAM_MAX_UPLOAD_MB", "49")),
            max_items_per_link=int(os.getenv("MAX_ITEMS_PER_LINK", "8")),
            ytdlp_format=os.getenv("YTDLP_FORMAT", "best[ext=mp4]/best").strip(),
            send_as_document=os.getenv("SEND_AS_DOCUMENT", "true").strip().lower()
            in {"1", "true", "yes", "on"},
        )


@dataclass(frozen=True)
class DownloadResult:
    title: str
    files: list[Path]


def first_url(text: str) -> str | None:
    match = URL_RE.search(text)
    if not match:
        return None
    return match.group(0).rstrip(".,;)]}")


def is_supported_url(url: str) -> bool:
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    if host.startswith("m."):
        host = host[2:]
    return any(host == supported or host.endswith(f".{supported}") for supported in SUPPORTED_HOSTS)


def ytdlp_options(download_dir: Path, settings: Settings) -> dict:
    options = {
        "format": settings.ytdlp_format,
        "outtmpl": str(download_dir / "%(extractor_key)s-%(id)s-%(title).80s.%(ext)s"),
        "restrictfilenames": True,
        "trim_file_name": 120,
        "quiet": True,
        "no_warnings": True,
        "ignoreerrors": False,
        "noplaylist": False,
        "playlistend": settings.max_items_per_link,
        "max_filesize": settings.max_upload_bytes,
        "retries": 3,
        "fragment_retries": 3,
        "socket_timeout": 30,
        "merge_output_format": "mp4",
    }
    if settings.cookies_file:
        options["cookiefile"] = str(settings.cookies_file)
    return options


def paths_from_info(info: dict | None) -> Iterable[Path]:
    if not info:
        return

    for item in info.get("requested_downloads") or []:
        filepath = item.get("filepath")
        if filepath:
            yield Path(filepath)

    for key in ("filepath", "_filename", "filename"):
        filepath = info.get(key)
        if filepath:
            yield Path(filepath)

    for entry in info.get("entries") or []:
        if entry:
            yield from paths_from_info(entry)


def downloaded_files_from(info: dict, download_dir: Path) -> list[Path]:
    candidates = {path.resolve() for path in paths_from_info(info) if path.exists()}
    if not candidates:
        candidates = {
            path.resolve()
            for path in download_dir.iterdir()
            if path.is_file() and path.suffix not in {".part", ".ytdl"}
        }

    return sorted(candidates, key=lambda path: path.stat().st_mtime)


def download_media(url: str, download_dir: Path, settings: Settings) -> DownloadResult:
    with YoutubeDL(ytdlp_options(download_dir, settings)) as ydl:
        info = ydl.extract_info(url, download=True)

    files = downloaded_files_from(info, download_dir)
    title = (info or {}).get("title") or "download"
    return DownloadResult(title=title, files=files)


def human_size(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024
    return f"{num_bytes} B"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    del context
    await update.effective_message.reply_text(
        "Send me an Instagram or Facebook post/reel/video link and I will download the media."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    settings: Settings = context.application.bot_data["settings"]
    cookies_status = "enabled" if settings.cookies_file else "not configured"
    send_mode = "document" if settings.send_as_document else "video preview when possible"
    await update.effective_message.reply_text(
        "Just send one Instagram/Facebook URL.\n"
        f"Max upload: {settings.max_upload_mb} MB\n"
        f"Carousel limit: {settings.max_items_per_link} files\n"
        f"Cookies: {cookies_status}\n"
        f"Send mode: {send_mode}"
    )


async def send_downloaded_file(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    file_path: Path,
    caption: str,
) -> None:
    chat_id = update.effective_chat.id
    suffix = file_path.suffix.lower()

    if not settings.send_as_document and suffix in VIDEO_EXTENSIONS:
        await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.UPLOAD_VIDEO)
        try:
            with file_path.open("rb") as media:
                await update.effective_message.reply_video(
                    video=media,
                    caption=caption,
                    supports_streaming=True,
                    read_timeout=120,
                    write_timeout=120,
                    connect_timeout=30,
                    pool_timeout=30,
                )
            return
        except TelegramError as exc:
            logging.warning("send_video failed for %s: %s", file_path, exc)

    await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.UPLOAD_DOCUMENT)
    with file_path.open("rb") as media:
        await update.effective_message.reply_document(
            document=media,
            caption=caption,
            read_timeout=120,
            write_timeout=120,
            connect_timeout=30,
            pool_timeout=30,
        )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    settings: Settings = context.application.bot_data["settings"]
    message = update.effective_message
    text = message.text or ""
    url = first_url(text)

    if not url:
        await message.reply_text("Please send a valid Instagram or Facebook link.")
        return

    if not is_supported_url(url):
        await message.reply_text("I only support Instagram and Facebook links.")
        return

    status = await message.reply_text("Downloading...")
    with tempfile.TemporaryDirectory(prefix="tg_media_") as temp_dir:
        try:
            result = await asyncio.to_thread(download_media, url, Path(temp_dir), settings)
        except DownloadError as exc:
            await status.edit_text(
                "Download failed. If this link needs login, export cookies.txt and set YTDLP_COOKIES_FILE."
            )
            logging.warning("yt-dlp download failed for %s: %s", url, exc)
            return
        except Exception:
            logging.exception("Unexpected error while downloading %s", url)
            await status.edit_text("Something went wrong while downloading this link.")
            return

        if not result.files:
            await status.edit_text("No downloadable media was found for this link.")
            return

        await status.edit_text(f"Uploading {len(result.files)} file(s)...")
        sent_count = 0
        for index, file_path in enumerate(result.files, start=1):
            file_size = file_path.stat().st_size
            if file_size > settings.max_upload_bytes:
                await message.reply_text(
                    f"Skipped {file_path.name}: {human_size(file_size)} is bigger than "
                    f"{settings.max_upload_mb} MB."
                )
                continue

            caption = result.title
            if len(result.files) > 1:
                caption = f"{result.title} ({index}/{len(result.files)})"
            await send_downloaded_file(update, context, file_path, caption[:1024])
            sent_count += 1

        if sent_count:
            await status.delete()
        else:
            await status.edit_text("Downloaded media was too large to send in Telegram.")


def main() -> None:
    logging.basicConfig(
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        level=logging.INFO,
    )
    settings = Settings.from_env()
    application = Application.builder().token(settings.bot_token).build()
    application.bot_data["settings"] = settings

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logging.info("Bot started. Send Ctrl+C to stop.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
