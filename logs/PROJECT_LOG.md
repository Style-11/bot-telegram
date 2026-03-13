# 📋 PROJECT_LOG.md

Automatic log of bot activity, commands, downloads and errors.

_Created: 2026-03-13 00:00 UTC_

---

## Refactoring – 2026-03-13

### New structure

```
bot-telegram/
├── config.py                  # Centralised configuration
├── main.py                    # Entry point, handler registration
├── requirements.txt
├── Dockerfile
├── .env.example
├── commands/
│   ├── autodetect.py          # Link auto-detection with inline buttons
│   ├── buscar.py              # YouTube search
│   ├── clima.py               # Weather
│   ├── ia.py                  # AI chat (Groq)
│   ├── instagram.py           # Instagram downloader
│   ├── juego.py               # Games (trivia, RPS)
│   ├── meme.py                # Random meme
│   ├── menu.py                # /start, /menu
│   ├── musica.py              # Audio MP3 download
│   ├── playlist.py            # YouTube playlist download
│   ├── qr_cmd.py              # QR code generator
│   ├── spotify.py             # Spotify info + YouTube fallback
│   ├── sticker.py             # Image → sticker
│   ├── tiktok.py              # TikTok downloader
│   ├── traducir.py            # Text translation
│   └── video.py               # Video download with quality selector
└── utils/
    ├── cache.py               # Persistent download cache (JSON)
    ├── converter.py           # ffmpeg video compression
    ├── download.py            # yt-dlp wrapper (audio/video/playlist)
    ├── logger.py              # PROJECT_LOG.md writer
    ├── queue_manager.py       # Async download queue / per-user limits
    └── validator.py           # URL pattern validation
```

### Commands added

| Command | Description |
|---------|-------------|
| `/buscar <query>` | Search YouTube and pick a result |
| `/tiktok <url>` | Download TikTok video |
| `/instagram <url>` | Download Instagram reel/post |
| `/playlist <url>` | Download YouTube playlist (up to 20 tracks) |
| `/spotify <url>` | Show Spotify track info, download MP3 via YouTube |

### Improvements

- Audio quality raised to **320 kbps** MP3
- Video quality up to **1080p** with automatic ffmpeg compression when > 50 MB
- Inline keyboard buttons for quality selection (`/video`) and format choice (auto-detect)
- Per-user download limit (`MAX_DOWNLOADS_PER_USER = 5`)
- Global concurrency semaphore (`MAX_CONCURRENT_DOWNLOADS = 3`)
- Persistent cache (`downloads_cache.json`, 24 h TTL)
- Automatic PROJECT_LOG.md entries for every command, download and error

---

