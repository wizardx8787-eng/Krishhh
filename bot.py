#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════╗
║        ᴍᴏᴍᴏ x ᴍᴜꜱɪᴄ ʙᴏᴛ — ᴜʟᴛʀᴀ-ꜰᴀsᴛ ᴍᴘ3 & ᴀᴜᴛᴏᴘʟᴀʏ         ║
║                         ʙʏ- ꧊༨ l᱂ 𐏑 𝛅 𐏑⃪⃪⃪⃪⃪⃪𐏑 𐏑⃪⃪⃪⃪⃪⃪𐏑                           ║
╚══════════════════════════════════════════════════════════════╝

Pure, Ultra-Fast, Ad-Free Telegram VC MP3 Music Bot (Python 3.9+ | Async)
Install:
    pip install "python-telegram-bot>=20.7" pyrofork tgcrypto py-tgcalls "yt-dlp[default]" pillow
"""

from __future__ import annotations

import asyncio
import html
import io
import logging
import os
import random
import re
import time
import urllib.parse
import urllib.request
from collections import deque
from typing import Any, Dict, List, Optional, Set, Tuple

from telegram import (
    BotCommand,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    MenuButtonCommands,
    Update,
)
from telegram.constants import ChatType, ParseMode
from telegram.error import BadRequest, TelegramError
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# ==============================================================================
#  CONFIGURATION — RAILWAY VARIABLES / DIRECT CONFIG
# ==============================================================================
BOT_TOKEN: str = os.getenv("BOT_TOKEN", "9266195272:AAFIZCPO342BHoNGd_WtGG-224PDqhRHVck").strip()
OWNER_ID: int = int((os.getenv("OWNER_ID", "8712938014") or "8712938014").strip())
API_ID: int = int((os.getenv("API_ID", "36734674") or "36734674").strip())
API_HASH: str = os.getenv("API_HASH", "818df1a4215ea58c4f9ffd91329348d2").strip()
STRING_SESSION: str = os.getenv("STRING_SESSION", "BQCZzqEAdJBRNxRAGnIFQsohmv_OcGZDgkxB9kVATnxY-yrK_e3VpHw_wve88UabzGyGg783rqxu6mXDqJIEQBPrEaXBuJhyBMBu0-w6E6-P2XJYwa68rmTvID4OxlB7_m_Lls35-hi1IIA_J76-p9r7B5b6UnJDEi-JMM-HzB0iXB8kKCjxFnanuwRroplPCaDHkZOzNejWzuCClbRZPh-nfM4XpoKgTJBPfT-bor2AvsC7AXnqijJ5dpA5TUM2o7Wx0chgbPL69PYxhWMgnJ1AJjVEa-l6KfBJr5hGnB4HmHA9VEwsG-Pb5yTAAk1Z16DZbK9r3GkNcbznOgeeYHFvjsbSPQAAAAIk0VMcAA").strip()
YT_COOKIES: str = os.getenv("YT_COOKIES", "").strip()

BOT_NAME: str = "𝁤❛.ϻ 𝛐 ϻ 𝛐   ✘   ϻ֟፝ 𝛖 𝐬 𝛊 𝐜   𝛃 𝛐 𝛕💗𓂃•"
DEV_NAME: str = "꧊༨ l᱂ 𐏑 𝛅 𐏑⃪⃪⃪⃪⃪⃪𐏑 𐏑⃪⃪⃪⃪⃪⃪𐏑"
BRAND: str = f"ʙʏ- {DEV_NAME}"
BOT_BIO: str = (
    "❖ ᴜʟᴛʀᴀ-ꜰᴀꜱᴛ ᴀᴅ-ꜰʀᴇᴇ ᴍᴘ3 ᴠᴄ ᴍᴜꜱɪᴄ\n"
    "◆ 320ᴋʙᴘꜱ • ᴀᴜᴛᴏᴘʟᴀʏ • ᴢᴇʀᴏ ʟᴀɢ\n"
    f"🫧 ᴅᴇᴠ ➪ {DEV_NAME} ✓"
)

# ==============================================================================
#  OPTIONAL DEPENDENCIES
# ==============================================================================
try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    import yt_dlp
    HAS_YTDLP = True
except ImportError:
    HAS_YTDLP = False

HAS_VC_MUSIC = False
PYTGCALLS_V2 = False
VC_IMPORT_ERROR = ""
try:
    from pyrogram import Client as PyroClient
    from pyrogram.errors import UserAlreadyParticipant
    import pyrogram.errors as _pyro_errs
    if not hasattr(_pyro_errs, "GroupcallForbidden"):
        class GroupcallForbidden(Exception):
            pass
        _pyro_errs.GroupcallForbidden = GroupcallForbidden
    from pytgcalls import PyTgCalls
    try:
        from pytgcalls.types import MediaStream, AudioQuality
        PYTGCALLS_V2 = True
        HAS_VC_MUSIC = True
    except ImportError:
        from pytgcalls.types.input_stream import AudioPiped
        from pytgcalls.types.input_stream.quality import HighQualityAudio
        PYTGCALLS_V2 = False
        HAS_VC_MUSIC = True
except Exception as _vc_err:
    HAS_VC_MUSIC = False
    VC_IMPORT_ERROR = f"{type(_vc_err).__name__}: {_vc_err}"

# ==============================================================================
#  LOGGING
# ==============================================================================
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger("WizardMusicBot")

# ==============================================================================
#  GLOBAL RUNTIME STATE (IN-MEMORY = ZERO DB LATENCY)
# ==============================================================================
ASSISTANT_CLIENT: Any = None
VC_CALLS: Any = None
VC_READY: bool = False
VC_STATUS_REASON: str = "Not initialized"
BOT_USERNAME: str = ""

MUSIC_STATE: Dict[int, Dict[str, Any]] = {}
PROCESSING_EMOJIS: List[str] = ["🎧", "🎵", "🎶", "🔥", "⚡", "🎹", "🎷"]


def _get_state(chat_id: int) -> Dict[str, Any]:
    if chat_id not in MUSIC_STATE:
        MUSIC_STATE[chat_id] = {
            "current": None,
            "queue": deque(),
            "loop": False,
            "paused": False,
            "autoplay": True,
            "volume": 100,
            "started_at": 0.0,
            "msg": None,
            "is_photo": False,
            "timer_task": None,
            "history": [],
            "vid_history": set(),
            "next_auto": None,
        }
    return MUSIC_STATE[chat_id]


def _mention(user_id: int, name: str) -> str:
    return f'<a href="tg://user?id={user_id}">{html.escape(name or "User")}</a>'


def _fmt_sec(sec: int) -> str:
    sec = max(0, sec)
    m, s = divmod(sec, 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def _http_json(url: str, timeout: int = 5) -> Any:
    import json
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
            )
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="ignore"))


# ==============================================================================
#  PREMIUM SONG CARD & SYMBOL-ONLY CONTROLS
# ==============================================================================
def _timer_label(chat_id: int) -> str:
    st = _get_state(chat_id)
    cur = st["current"]
    if not cur:
        return "00:00 ────────── 00:00"
    dur = cur.get("dur_sec", 0)
    elapsed = int(time.time() - st["started_at"]) if st["started_at"] else 0
    if dur > 0:
        elapsed = min(elapsed, dur)
        pos = max(0, min(9, int((elapsed / dur) * 10)))
        bar = "─" * pos + "●" + "─" * (9 - pos)
        return f"{_fmt_sec(elapsed)} {bar} {_fmt_sec(dur)}"
    return f"{_fmt_sec(elapsed)} ────●──── ʟɪᴠᴇ"


def _song_card_caption(chat_id: int) -> str:
    st = _get_state(chat_id)
    cur = st["current"]
    if not cur:
        return f"<blockquote>❖ ꜱᴛᴏᴘᴘᴇᴅ • {BRAND}</blockquote>"

    singer_txt = html.escape(cur.get("singer") or "Unknown Artist")
    dur_sec = cur.get("dur_sec", 0)
    if dur_sec > 0:
        m, s = divmod(dur_sec, 60)
        dur_str = f"{m}:{s:02d} ᴍɪɴᴜᴛᴇꜱ"
    else:
        dur_str = "ʟɪᴠᴇ"

    title_html = html.escape(cur["title"])
    if cur.get("webpage"):
        title_html = f'<a href="{html.escape(cur["webpage"])}">{title_html}</a>'

    req_display = _mention(cur["req_id"], cur["req_name"])
    status_hdr = "❖ ᴘᴀᴜꜱᴇᴅ" if st["paused"] else "❖ ꜱᴛᴀʀᴛᴇᴅ ꜱᴛʀᴇᴀᴍɪɴɢ"

    return (
        f"<blockquote>{status_hdr} • {BRAND}</blockquote>\n\n"
        f"<blockquote>◈ ᴛɪᴛʟᴇ : {title_html}\n"
        f"◈ ꜱɪɴɢᴇʀ : {singer_txt}\n"
        f"◈ ᴅᴜʀᴀᴛɪᴏɴ : {dur_str}\n"
        f"◈ ʙʏ : {req_display}</blockquote>"
    )


BOT_START_TIME: float = time.time()
_SEEN_USERS: set = set()
_SEEN_CHATS: set = set()


def _btn(text: str, style: Optional[str] = None, **kwargs) -> InlineKeyboardButton:
    """Create InlineKeyboardButton with optional Telegram Bot API button color style (danger/primary/success)."""
    if style:
        try:
            return InlineKeyboardButton(text, api_kwargs={"style": style}, **kwargs)
        except TypeError:
            pass
    return InlineKeyboardButton(text, **kwargs)


def _get_fast_stats() -> Dict[str, str]:
    """Zero-dependency, <0.1ms system stats (no psutil overhead)."""
    up = int(time.time() - BOT_START_TIME)
    h, rem = divmod(up, 3600)
    m, s = divmod(rem, 60)
    uptime_str = f"{h:02d}ʜ:{m:02d}ᴍ:{s:02d}ꜱ"

    storage_str = "0.0%"
    try:
        st = os.statvfs("/")
        total = st.f_blocks * st.f_frsize
        used = (st.f_blocks - st.f_bfree) * st.f_frsize
        if total > 0:
            storage_str = f"{(used / total) * 100:.1f}%"
    except Exception:
        pass

    cpu_str = "0.0%"
    try:
        load1 = os.getloadavg()[0]
        cores = os.cpu_count() or 1
        cpu_str = f"{min(100.0, (load1 / cores) * 100):.1f}%"
    except Exception:
        pass

    ram_str = "0.0%"
    try:
        mem_total = mem_avail = 0
        with open("/proc/meminfo", "r", encoding="utf-8") as mf:
            for line in mf:
                if line.startswith("MemTotal:"):
                    mem_total = int(line.split()[1])
                elif line.startswith("MemAvailable:"):
                    mem_avail = int(line.split()[1])
                if mem_total and mem_avail:
                    break
        if mem_total > 0:
            ram_str = f"{((mem_total - mem_avail) / mem_total) * 100:.1f}%"
    except Exception:
        pass

    return {
        "uptime": uptime_str,
        "storage": storage_str,
        "cpu": cpu_str,
        "ram": ram_str,
        "users": str(max(1, len(_SEEN_USERS))),
        "chats": str(max(1, len(_SEEN_CHATS))),
    }


def _welcome_caption(u: Any) -> str:
    st = _get_fast_stats()
    bot_link = (
        f'<a href="https://t.me/{BOT_USERNAME}">{html.escape(BOT_NAME)}</a>'
        if BOT_USERNAME
        else f"<b>{html.escape(BOT_NAME)}</b>"
    )
    dev_link = (
        f'<a href="tg://user?id={OWNER_ID}">{html.escape(DEV_NAME)}</a>'
        if OWNER_ID
        else f"<b>{html.escape(DEV_NAME)}</b>"
    )
    return (
        f"ʜᴇʟʟᴏ {_mention(u.id, u.first_name)}, 🥀\n\n"
        f"ɪᴛ'ꜱ ᴍᴇ {bot_link} !\n\n"
        f"┌───────────────────────◆\n"
        f"├─ ◆ ꜱᴜᴘᴘᴏʀᴛᴇᴅ : ʏᴏᴜᴛᴜʙᴇ ᴍᴜꜱɪᴄ &amp; ʟɪɴᴋꜱ,\n"
        f"├─ ◆ ʜɪɢʜ-ǫᴜᴀʟɪᴛʏ ᴍᴘ3 &amp; ɴᴏɴ-ꜱᴛᴏᴘ ᴀᴜᴛᴏᴘʟᴀʏ.\n"
        f"└───────────────────────◆\n\n"
        f"┌───────────────────────◆\n"
        f"├─ ➥ ᴜᴘᴛɪᴍᴇ : <code>{st['uptime']}</code>\n"
        f"├─ ➥ ꜱᴛᴏʀᴀɢᴇ : <code>{st['storage']}</code>\n"
        f"├─ ➥ ᴄᴘᴜ ʟᴏᴀᴅ : <code>{st['cpu']}</code>\n"
        f"├─ ➥ ʀᴀᴍ ᴜꜱᴀɢᴇ : <code>{st['ram']}</code>\n"
        f"├─ ➥ ᴜꜱᴇʀꜱ : <code>{st['users']}</code>\n"
        f"├─ ➥ ᴄʜᴀᴛꜱ : <code>{st['chats']}</code>\n"
        f"└───────────────────────◆\n\n"
        f"🫧 ᴅᴇᴠᴇʟᴏᴘᴇʀ 🪽 ➪ {dev_link} ✓"
    )


def _welcome_kb() -> InlineKeyboardMarkup:
    rows = []
    if BOT_USERNAME:
        rows.append([
            _btn("「 ᴀᴅᴅ ᴍᴇ ᴛᴏ ɢʀᴏᴜᴘ ✦ 」", style="danger", url=f"https://t.me/{BOT_USERNAME}?startgroup=true")
        ])
    row2 = []
    if OWNER_ID:
        row2.append(_btn(f"⚡ ᴅᴇᴠ • {DEV_NAME}", style="primary", url=f"tg://user?id={OWNER_ID}"))
    row2.append(_btn("🎵 ʜᴇʟᴘ & ᴄᴏᴍᴍᴀɴᴅꜱ", style="danger", callback_data="ui:cmds"))
    rows.append(row2)
    return InlineKeyboardMarkup(rows)


def _song_controls_kb(chat_id: int) -> InlineKeyboardMarkup:
    st = _get_state(chat_id)
    auto_sym = "∞" if st["autoplay"] else "⊘"
    rows = [
        [
            _btn(_timer_label(chat_id), callback_data=f"mus:noop:{chat_id}"),
        ],
        [
            _btn("▷", style="danger", callback_data=f"mus:resume:{chat_id}"),
            _btn("II", style="danger", callback_data=f"mus:pause:{chat_id}"),
            _btn("↻", style="danger", callback_data=f"mus:loop:{chat_id}"),
            _btn("⊳⊳", style="danger", callback_data=f"mus:skip:{chat_id}"),
            _btn("▢", style="danger", callback_data=f"mus:stop:{chat_id}"),
        ],
        [
            _btn("−", style="primary", callback_data=f"mus:vdown:{chat_id}"),
            _btn(auto_sym, style="success" if st["autoplay"] else "danger", callback_data=f"mus:auto:{chat_id}"),
            _btn("+", style="primary", callback_data=f"mus:vup:{chat_id}"),
        ],
    ]
    last_row = []
    if BOT_USERNAME:
        last_row.append(
            _btn("Add Me +", style="success", url=f"https://t.me/{BOT_USERNAME}?startgroup=true")
        )
    last_row.append(_btn("✕", style="danger", callback_data=f"mus:close:{chat_id}"))
    rows.append(last_row)
    return InlineKeyboardMarkup(rows)


# ==============================================================================
#  ULTRA-FAST MP3 ENGINE (<4s) — YOUTUBE FIRST + RD MIX AUTOPLAY + BACKUP
# ==============================================================================
_TRACK_CACHE: Dict[str, Tuple[float, Dict[str, Any]]] = {}


def _get_cookiefile() -> Optional[str]:
    if YT_COOKIES:
        cpath = "/tmp/yt_cookies.txt"
        try:
            with open(cpath, "w", encoding="utf-8") as cf:
                cf.write(YT_COOKIES)
            return cpath
        except Exception:
            pass
    if os.path.exists("cookies.txt"):
        return "cookies.txt"
    return None


def _pick_audio_url(info: Dict[str, Any]) -> Tuple[Optional[str], Dict[str, str]]:
    """Pick the cleanest direct HTTPS audio stream URL + headers so ffmpeg never plays silence or 403s."""
    base_hdrs = dict(info.get("http_headers") or {})
    direct = info.get("url")
    if direct and "mhtml" not in str(info.get("ext", "")) and "m3u8" not in str(direct):
        return direct, base_hdrs

    fmts = [
        f for f in (info.get("formats") or [])
        if f.get("url") and f.get("ext") != "mhtml" and f.get("protocol") != "mhtml"
    ]
    # 1. Best direct HTTPS audio-only (m4a/mp4/webm — instant ffmpeg open, zero HLS lag)
    direct_a = [
        f for f in fmts
        if f.get("acodec") not in (None, "none")
        and f.get("vcodec") in (None, "none")
        and str(f.get("protocol") or "").startswith("http")
        and "m3u8" not in str(f.get("protocol") or "")
        and "m3u8" not in str(f.get("url") or "")
    ]
    if direct_a:
        # Prefer m4a/mp4a (AAC) or highest abr for crystal-clear PyTgCalls audio
        direct_a.sort(key=lambda f: (1 if f.get("ext") == "m4a" else 0, float(f.get("abr") or f.get("tbr") or 0)))
        best = direct_a[-1]
        return best["url"], dict(best.get("http_headers") or base_hdrs)

    # 2. Any audio-only format
    a_only = [f for f in fmts if f.get("acodec") not in (None, "none") and f.get("vcodec") in (None, "none")]
    if a_only:
        best = a_only[-1]
        return best["url"], dict(best.get("http_headers") or base_hdrs)

    # 3. Any muxed stream with audio
    has_a = [f for f in fmts if f.get("acodec") not in (None, "none")]
    if has_a:
        best = has_a[-1]
        return best["url"], dict(best.get("http_headers") or base_hdrs)

    return None, base_hdrs


def _jiosaavn_backup(query: str, skip_titles: Optional[Set[str]] = None) -> Optional[Dict[str, Any]]:
    """Fast backup extractor used ONLY when YouTube fails or rate-limits."""
    q = urllib.parse.quote(query)
    endpoints = [
        f"https://saavn.sumit.co/api/search/songs?query={q}&limit=15",
        f"https://jiosaavn-api-privatecvc2.vercel.app/search/songs?query={q}",
    ]
    skip_lower = {s.lower() for s in (skip_titles or set())}
    for ep in endpoints:
        try:
            data = _http_json(ep, timeout=4)
            results = (data.get("data") or {}).get("results") or []
            for item in results:
                title = html.unescape(item.get("name") or "").strip()
                if not title or title.lower() in skip_lower:
                    continue
                durls = item.get("downloadUrl") or []
                stream_url = ""
                for d in reversed(durls):
                    u = d.get("url") or d.get("link") or ""
                    if u:
                        stream_url = u
                        break
                if not stream_url:
                    continue
                imgs = item.get("image") or []
                thumb = ""
                for im in reversed(imgs):
                    u = im.get("url") or im.get("link") or ""
                    if u:
                        thumb = u
                        break
                dur = int(item.get("duration") or 0)
                artists_obj = item.get("artists") or {}
                prim = artists_obj.get("primary") or [] if isinstance(artists_obj, dict) else []
                singer = ", ".join(a.get("name", "") for a in prim[:2] if a.get("name")) or item.get("primaryArtists") or "Unknown Artist"
                return {
                    "vid": "",
                    "title": title[:70],
                    "singer": html.unescape(str(singer))[:50],
                    "url": stream_url,
                    "headers": {},
                    "thumb": thumb,
                    "webpage": item.get("url") or "",
                    "dur_sec": dur,
                }
        except Exception:
            continue
    return None


def _soundcloud_backup(query: str) -> Optional[Dict[str, Any]]:
    """Secondary fallback via SoundCloud if both YouTube and JioSaavn fail."""
    if not HAS_YTDLP:
        return None
    try:
        with yt_dlp.YoutubeDL({"format": "bestaudio/best", "quiet": True, "no_warnings": True, "socket_timeout": 4}) as ydl:
            info = ydl.extract_info(f"scsearch1:{query}", download=False)
            if "entries" in info and info["entries"]:
                info = info["entries"][0]
            url, hdrs = _pick_audio_url(info)
            if url:
                return {
                    "vid": "",
                    "title": (info.get("title") or "Unknown Track")[:70],
                    "singer": str(info.get("uploader") or "SoundCloud")[:50],
                    "url": url,
                    "headers": hdrs,
                    "thumb": info.get("thumbnail") or "",
                    "webpage": info.get("webpage_url") or "",
                    "dur_sec": int(info.get("duration") or 0),
                }
    except Exception:
        pass
    return None


def _extract_yt_single(query: str) -> Optional[Dict[str, Any]]:
    """Ultra-fast YouTube extractor: tries android_vr/ios FIRST (~1.5s, no JS delay), then cookie web clients."""
    if not HAS_YTDLP:
        return None
    cookie_path = _get_cookiefile()
    # Fast mobile clients FIRST (no slow JS n-sig solver -> plays under 3-5s!)
    client_sets: List[Tuple[List[str], bool]] = [
        (["android_vr", "ios"], False),
    ]
    if cookie_path:
        client_sets.append((["web_safari", "web_embedded"], True))
    client_sets.append((["tv_embedded", "mweb"], False))

    for clients, use_cookie in client_sets:
        opts: Dict[str, Any] = {
            "quiet": True,
            "no_warnings": True,
            "noplaylist": True,
            "default_search": "ytsearch1",
            "format": "bestaudio[ext=m4a]/bestaudio/best",
            "source_address": "0.0.0.0",
            "geo_bypass": True,
            "nocheckcertificate": True,
            "ignore_no_formats_error": True,
            "socket_timeout": 3,
            "retries": 1,
            "extractor_retries": 1,
            "extractor_args": {"youtube": {"player_client": clients}},
        }
        if use_cookie and cookie_path:
            opts["cookiefile"] = cookie_path
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(query, download=False)
                if not info:
                    continue
                if "entries" in info:
                    entries = [e for e in info["entries"] if e]
                    if not entries:
                        continue
                    info = entries[0]
                url, hdrs = _pick_audio_url(info)
                if url:
                    dur = int(info.get("duration") or 0)
                    singer = info.get("artist") or info.get("creator") or info.get("uploader") or "YouTube"
                    vid = info.get("id") or ""
                    return {
                        "vid": vid,
                        "title": (info.get("title") or "Unknown Track")[:70],
                        "singer": str(singer)[:50],
                        "url": url,
                        "headers": hdrs,
                        "thumb": info.get("thumbnail") or (f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg" if vid else ""),
                        "webpage": info.get("webpage_url") or (f"https://www.youtube.com/watch?v={vid}" if vid else ""),
                        "dur_sec": dur,
                    }
        except Exception:
            continue
    return None


def _extract_mp3_sync(query: str) -> Dict[str, Any]:
    """YouTube FIRST (<4s) -> JioSaavn backup -> SoundCloud backup."""
    qkey = query.strip().lower()
    cached = _TRACK_CACHE.get(qkey)
    if cached and (time.time() - cached[0]) < 1200:
        return dict(cached[1])

    is_url = query.startswith(("http://", "https://"))

    # 1. Primary: YouTube
    track = _extract_yt_single(query)
    if track:
        _TRACK_CACHE[qkey] = (time.time(), dict(track))
        return track

    # 2. Backup: JioSaavn (only if YouTube fails/blocks)
    if not is_url:
        saavn = _jiosaavn_backup(query)
        if saavn:
            _TRACK_CACHE[qkey] = (time.time(), dict(saavn))
            return saavn

        # 3. Backup: SoundCloud
        sc = _soundcloud_backup(query)
        if sc:
            _TRACK_CACHE[qkey] = (time.time(), dict(sc))
            return sc

    raise ValueError("Track not found on YouTube or backup sources")


def _extract_autoplay_sync(
    last_title: str,
    last_singer: str,
    history: List[str],
    last_vid: str = "",
    vid_history: Optional[Set[str]] = None,
) -> Optional[Dict[str, Any]]:
    """Same-vibe YouTube Radio Mix (RD{vid}) AutoPlay -> Artist/Similar search -> JioSaavn backup."""
    clean_q = re.sub(r"\(.*?\)|\[.*?\]|official.*|video.*|audio.*|lyric.*|full song.*", "", last_title, flags=re.I).strip()
    clean_singer = re.sub(r"\s*-\s*topic$", "", (last_singer or "").split(",")[0], flags=re.I).strip()
    hist_set = set(history[-30:])
    hist_lower = {h.lower() for h in hist_set}
    seen_vids = set(vid_history or set())
    if last_vid:
        seen_vids.add(last_vid)

    flat_opts: Dict[str, Any] = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": "in_playlist",
        "skip_download": True,
        "playlistend": 20,
        "socket_timeout": 4,
    }

    # 1. BEST MATCH: YouTube's official Auto-Mix Radio for this exact song (list=RD{vid})!
    #    Automatically matches exact mood, language, genre & vibe (sad/romantic/punjabi/phonk/english/bhajan).
    if HAS_YTDLP and last_vid:
        try:
            mix_url = f"https://www.youtube.com/watch?v={last_vid}&list=RD{last_vid}"
            with yt_dlp.YoutubeDL(flat_opts) as ydl:
                res = ydl.extract_info(mix_url, download=False)
                entries = (res or {}).get("entries") or []
            for e in entries:
                if not e:
                    continue
                vid = e.get("id") or ""
                title = (e.get("title") or "").strip()
                dur = int(e.get("duration") or 0)
                if not vid or not title or vid in seen_vids or title.lower() in hist_lower:
                    continue
                if dur and (dur < 60 or dur > 720):
                    continue
                track = _extract_yt_single(f"https://www.youtube.com/watch?v={vid}")
                if track and track["title"].lower() not in hist_lower:
                    return track
        except Exception:
            pass

    # 2. Same-vibe YouTube search (exact singer + similar song query — NO random unrelated genre mixes!)
    queries: List[str] = []
    if clean_q and clean_singer and clean_singer.lower() not in ("unknown artist", "youtube", "soundcloud"):
        queries.append(f"{clean_singer} similar songs {clean_q}")
        queries.append(f"{clean_singer} best songs audio")
    if clean_q:
        queries.append(f"songs like {clean_q}")
        queries.append(f"{clean_q} similar song")

    if HAS_YTDLP:
        for q in queries:
            try:
                with yt_dlp.YoutubeDL(flat_opts) as ydl:
                    res = ydl.extract_info(f"ytsearch12:{q}", download=False)
                    entries = (res or {}).get("entries") or []
            except Exception:
                continue
            for e in entries:
                if not e:
                    continue
                vid = e.get("id") or ""
                title = (e.get("title") or "").strip()
                dur = int(e.get("duration") or 0)
                if not vid or not title or vid in seen_vids or title.lower() in hist_lower:
                    continue
                if dur and (dur < 60 or dur > 720):
                    continue
                track = _extract_yt_single(f"https://www.youtube.com/watch?v={vid}")
                if track and track["title"].lower() not in hist_lower:
                    return track

    # 3. Backup: Same-artist / same-song JioSaavn (only if YouTube failed)
    for q in [f"{clean_singer} songs" if clean_singer else "", f"{clean_q} song" if clean_q else ""]:
        if not q:
            continue
        res = _jiosaavn_backup(q, skip_titles=hist_set)
        if res:
            return res

    return None

def _make_wide_cover_sync(thumb_url: str) -> Optional[io.BytesIO]:
    if not HAS_PIL or not thumb_url:
        return None
    try:
        req = urllib.request.Request(thumb_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=3) as r:
            raw = r.read()
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        tw, th = 960, 540
        if abs((im.width / max(1, im.height)) - (16 / 9)) < 0.15:
            im = im.resize((tw, th))
            out = io.BytesIO()
            im.save(out, format="JPEG", quality=85)
            out.seek(0)
            return out
        bg = im.resize((tw, th)).point(lambda px: int(px * 0.30))
        fg_h = th - 32
        fg = im.resize((fg_h, fg_h)) if im.width == im.height else im.copy()
        if fg.height > fg_h:
            fg.thumbnail((tw - 32, fg_h))
        bg.paste(fg, ((tw - fg.width) // 2, (th - fg.height) // 2))
        out = io.BytesIO()
        bg.save(out, format="JPEG", quality=85)
        out.seek(0)
        return out
    except Exception:
        return None


# ==============================================================================
#  VC STREAMING & LIVE TIMER ENGINE
# ==============================================================================
_JOINED_CHATS: set = set()


async def _ensure_assistant(chat: Any, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not ASSISTANT_CLIENT or chat.id in _JOINED_CHATS:
        return
    try:
        await ASSISTANT_CLIENT.get_chat(chat.id)
        _JOINED_CHATS.add(chat.id)
        return
    except Exception:
        pass
    try:
        target = f"@{chat.username}" if getattr(chat, "username", None) else await context.bot.export_chat_invite_link(chat.id)
        try:
            await ASSISTANT_CLIENT.join_chat(target)
        except UserAlreadyParticipant:
            pass
        _JOINED_CHATS.add(chat.id)
    except Exception as e:
        logger.warning("Assistant auto-join skipped for %s: %s", chat.id, e)


async def _play_vc_audio(chat_id: int, track: Any) -> None:
    st = _get_state(chat_id)
    if isinstance(track, str):
        url, hdrs = track, {}
    else:
        url = track["url"]
        hdrs = track.get("headers") or {}
    if PYTGCALLS_V2:
        try:
            stream = MediaStream(
                url,
                audio_parameters=AudioQuality.HIGH,
                video_flags=MediaStream.Flags.IGNORE,
                headers=hdrs if hdrs else None,
                ffmpeg_parameters="-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
            )
        except TypeError:
            try:
                stream = MediaStream(
                    url,
                    audio_parameters=AudioQuality.HIGH,
                    video_flags=MediaStream.Flags.IGNORE,
                )
            except TypeError:
                stream = MediaStream(url, audio_parameters=AudioQuality.HIGH)
        await VC_CALLS.play(chat_id, stream)
        # Ensure assistant is unmuted in VC
        for fn_name in ("unmute_stream", "unmute"):
            fn = getattr(VC_CALLS, fn_name, None)
            if fn:
                try:
                    await fn(chat_id)
                except Exception:
                    pass
                break
    else:
        stream = AudioPiped(url, HighQualityAudio())
        try:
            await VC_CALLS.change_stream(chat_id, stream)
        except Exception:
            await VC_CALLS.join_group_call(chat_id, stream)
    if st["volume"] != 100:
        try:
            await VC_CALLS.change_volume_call(chat_id, st["volume"])
        except Exception:
            pass


async def _send_song_card(bot, chat_id: int, track: Dict[str, Any]) -> Tuple[Any, bool]:
    cap = _song_card_caption(chat_id)
    kb = _song_controls_kb(chat_id)
    thumb = track.get("thumb") or ""
    if thumb:
        try:
            wide = await asyncio.to_thread(_make_wide_cover_sync, thumb)
            sent = await bot.send_photo(
                chat_id, photo=wide or thumb, caption=cap, parse_mode=ParseMode.HTML, reply_markup=kb, has_spoiler=True
            )
            return sent, True
        except Exception:
            pass
    sent = await bot.send_message(chat_id, cap, parse_mode=ParseMode.HTML, reply_markup=kb)
    return sent, False


async def _edit_song_card(msg: Any, is_photo: bool, chat_id: int) -> None:
    cap = _song_card_caption(chat_id)
    kb = _song_controls_kb(chat_id)
    if is_photo:
        await msg.edit_caption(caption=cap, parse_mode=ParseMode.HTML, reply_markup=kb)
    else:
        await msg.edit_text(cap, parse_mode=ParseMode.HTML, reply_markup=kb)


def _start_timer(chat_id: int) -> None:
    st = _get_state(chat_id)
    if st.get("timer_task"):
        st["timer_task"].cancel()

    async def _ticker() -> None:
        try:
            while True:
                await asyncio.sleep(15)
                s = MUSIC_STATE.get(chat_id)
                if not s or not s["current"] or s["paused"] or not s.get("msg"):
                    continue
                try:
                    await _edit_song_card(s["msg"], s.get("is_photo", False), chat_id)
                except BadRequest:
                    pass
                except TelegramError:
                    break
        except asyncio.CancelledError:
            pass

    st["timer_task"] = asyncio.create_task(_ticker())


async def _prefetch_autoplay(chat_id: int) -> None:
    """Pre-fetch the next same-vibe AutoPlay track in background so transitions are instant (<0.5s)."""
    st = MUSIC_STATE.get(chat_id)
    if not st or not st.get("current") or not st.get("autoplay") or st.get("next_auto"):
        return
    cur = st["current"]
    try:
        nxt = await asyncio.to_thread(
            _extract_autoplay_sync,
            cur["title"],
            cur.get("singer", ""),
            list(st["history"]),
            cur.get("vid", ""),
            set(st["vid_history"]),
        )
        if nxt and MUSIC_STATE.get(chat_id) and MUSIC_STATE[chat_id].get("current") is cur:
            MUSIC_STATE[chat_id]["next_auto"] = nxt
    except Exception:
        pass


async def _play_next(chat_id: int, bot=None) -> None:
    st = _get_state(chat_id)
    if st.get("timer_task"):
        st["timer_task"].cancel()
        st["timer_task"] = None

    nxt = None
    if st["loop"] and st["current"]:
        nxt = st["current"]
    elif st["queue"]:
        nxt = st["queue"].popleft()
    elif st["autoplay"] and st["current"]:
        if st.get("next_auto"):
            nxt = st["next_auto"]
            st["next_auto"] = None
        else:
            nxt = await asyncio.to_thread(
                _extract_autoplay_sync,
                st["current"]["title"],
                st["current"].get("singer", ""),
                st["history"],
                st["current"].get("vid", ""),
                st["vid_history"],
            )
        if nxt:
            nxt["req_id"] = st["current"]["req_id"]
            nxt["req_name"] = st["current"]["req_name"]

    if not nxt:
        st["current"] = None
        st["paused"] = False
        try:
            if PYTGCALLS_V2:
                await VC_CALLS.leave_call(chat_id)
            else:
                await VC_CALLS.leave_group_call(chat_id)
        except Exception:
            pass
        return

    st["current"] = nxt
    st["history"].append(nxt["title"])
    if nxt.get("vid"):
        st["vid_history"].add(nxt["vid"])
    st["next_auto"] = None
    st["paused"] = False
    st["started_at"] = time.time()
    try:
        await _play_vc_audio(chat_id, nxt)
        if st["autoplay"]:
            asyncio.create_task(_prefetch_autoplay(chat_id))
        if bot:
            sent, is_p = await _send_song_card(bot, chat_id, nxt)
            st["msg"] = sent
            st["is_photo"] = is_p
            _start_timer(chat_id)
    except Exception as e:
        logger.error("VC next track error: %s", e)


# ==============================================================================
#  BOT COMMANDS (ENGLISH + AESTHETIC FONTS + QUOTES)
# ==============================================================================
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    u = update.effective_user
    chat = update.effective_chat
    if not u:
        return

    _SEEN_USERS.add(u.id)
    if chat and chat.type != ChatType.PRIVATE:
        _SEEN_CHATS.add(chat.id)

    caption = _welcome_caption(u)
    kb = _welcome_kb()

    if chat and chat.type == ChatType.PRIVATE:
        pfp_id = None
        try:
            photos = await context.bot.get_user_profile_photos(u.id, limit=1)
            if photos and photos.total_count > 0:
                pfp_id = photos.photos[0][-1].file_id
        except TelegramError:
            pass
        if pfp_id:
            await update.effective_message.reply_photo(
                pfp_id, caption=caption, parse_mode=ParseMode.HTML, reply_markup=kb, has_spoiler=True
            )
            return

    await update.effective_message.reply_html(caption, reply_markup=kb)


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        f"<blockquote>❖ ᴄᴏᴍᴍᴀɴᴅ ᴍᴇɴᴜ • {BRAND}</blockquote>\n\n"
        f"<blockquote>◈ /play &lt;ꜱᴏɴɢ&gt; — ᴘʟᴀʏ ᴍᴘ3 ɪɴ ᴠᴄ\n"
        f"◈ /pause | /resume — ᴘᴀᴜꜱᴇ / ʀᴇꜱᴜᴍᴇ\n"
        f"◈ /skip | /stop — ꜱᴋɪᴘ / ꜱᴛᴏᴘ ꜱᴛʀᴇᴀᴍ\n"
        f"◈ /queue | /np — ǫᴜᴇᴜᴇ &amp; ɴᴏᴡ ᴘʟᴀʏɪɴɢ\n"
        f"◈ /loop | /autoplay — ᴛᴏɢɢʟᴇ ʟᴏᴏᴘ / ᴀᴜᴛᴏᴘʟᴀʏ\n"
        f"◈ /volume &lt;1-200&gt; — ᴀᴅᴊᴜꜱᴛ ᴠᴄ ᴠᴏʟᴜᴍᴇ</blockquote>"
    )
    await update.effective_message.reply_html(text)


async def cb_ui(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    if query.data == "ui:cmds":
        text = (
            f"<blockquote>❖ ᴄᴏᴍᴍᴀɴᴅ ᴍᴇɴᴜ • {BRAND}</blockquote>\n\n"
            f"<blockquote>◈ /play &lt;ꜱᴏɴɢ&gt; — ᴘʟᴀʏ ᴍᴘ3 ɪɴ ᴠᴄ\n"
            f"◈ /pause | /resume — ᴘᴀᴜꜱᴇ / ʀᴇꜱᴜᴍᴇ\n"
            f"◈ /skip | /stop — ꜱᴋɪᴘ / ꜱᴛᴏᴘ ꜱᴛʀᴇᴀᴍ\n"
            f"◈ /queue | /np — ǫᴜᴇᴜᴇ &amp; ɴᴏᴡ ᴘʟᴀʏɪɴɢ\n"
            f"◈ /loop | /autoplay — ᴛᴏɢɢʟᴇ ʟᴏᴏᴘ / ᴀᴜᴛᴏᴘʟᴀʏ\n"
            f"◈ /volume &lt;1-200&gt; — ᴀᴅᴊᴜꜱᴛ ᴠᴄ ᴠᴏʟᴜᴍᴇ</blockquote>"
        )
        kb = InlineKeyboardMarkup([[_btn("⬅️ ʙᴀᴄᴋ", style="danger", callback_data="ui:back")]])
        try:
            if query.message and query.message.photo:
                await query.edit_message_caption(caption=text, parse_mode=ParseMode.HTML, reply_markup=kb)
            else:
                await query.edit_message_text(text, parse_mode=ParseMode.HTML, reply_markup=kb)
        except BadRequest:
            pass
    elif query.data == "ui:back":
        u = query.from_user
        caption = _welcome_caption(u)
        kb = _welcome_kb()
        try:
            if query.message and query.message.photo:
                await query.edit_message_caption(caption=caption, parse_mode=ParseMode.HTML, reply_markup=kb)
            else:
                await query.edit_message_text(caption, parse_mode=ParseMode.HTML, reply_markup=kb)
        except BadRequest:
            pass


async def cmd_play(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    msg = update.effective_message
    u = update.effective_user
    if u:
        _SEEN_USERS.add(u.id)
    if chat and chat.type != ChatType.PRIVATE:
        _SEEN_CHATS.add(chat.id)
    if chat.type == ChatType.PRIVATE:
        await msg.reply_html(f"<blockquote>❖ ɢʀᴏᴜᴘ ᴏɴʟʏ • {BRAND}</blockquote>\n<blockquote>◈ ᴀᴅᴅ ᴍᴇ ᴛᴏ ᴀ ɢʀᴏᴜᴘ ᴠᴏɪᴄᴇ ᴄʜᴀᴛ ᴛᴏ ᴘʟᴀʏ ᴍᴜꜱɪᴄ.</blockquote>")
        return
    if not VC_READY:
        await msg.reply_html(f"<blockquote>❖ ᴀꜱꜱɪꜱᴛᴀɴᴛ ᴏꜰꜰʟɪɴᴇ</blockquote>\n<blockquote>◈ ʀᴇᴀꜱᴏɴ : <code>{html.escape(VC_STATUS_REASON)}</code></blockquote>")
        return
    if not context.args:
        await msg.reply_html("<blockquote>❖ ᴜꜱᴀɢᴇ : <code>/play song name</code></blockquote>")
        return

    query_text = " ".join(context.args)

    # 1. Instantly delete user's /play command message
    try:
        await msg.delete()
    except TelegramError:
        pass

    # 2. Send animated emoji while processing
    anim_msg = await context.bot.send_message(chat.id, random.choice(PROCESSING_EMOJIS))

    try:
        track, _ = await asyncio.gather(
            asyncio.to_thread(_extract_mp3_sync, query_text),
            _ensure_assistant(chat, context),
        )
        track["req_id"] = u.id
        track["req_name"] = u.first_name
    except Exception as e:
        try:
            await anim_msg.edit_text(
                f"<blockquote>❖ ɴᴏᴛ ꜰᴏᴜɴᴅ</blockquote>\n<blockquote>◈ <code>{html.escape(str(e)[:120])}</code></blockquote>",
                parse_mode=ParseMode.HTML,
            )
        except TelegramError:
            pass
        return
    st = _get_state(chat.id)

    if st["current"] is not None:
        st["queue"].append(track)
        try:
            await anim_msg.edit_text(
                f"<blockquote>❖ ǫᴜᴇᴜᴇᴅ (#{len(st['queue'])}) • {BRAND}</blockquote>\n"
                f"<blockquote>◈ ᴛɪᴛʟᴇ : {html.escape(track['title'])}\n"
                f"◈ ʙʏ : {_mention(u.id, u.first_name)}</blockquote>",
                parse_mode=ParseMode.HTML,
                reply_markup=_song_controls_kb(chat.id),
            )
        except TelegramError:
            pass
        return

    st["current"] = track
    st["history"].append(track["title"])
    if track.get("vid"):
        st["vid_history"].add(track["vid"])
    st["next_auto"] = None
    st["paused"] = False
    st["started_at"] = time.time()
    try:
        await _play_vc_audio(chat.id, track)
        try:
            await anim_msg.delete()
        except TelegramError:
            pass
        sent, is_p = await _send_song_card(context.bot, chat.id, track)
        st["msg"] = sent
        st["is_photo"] = is_p
        _start_timer(chat.id)
        if st["autoplay"]:
            asyncio.create_task(_prefetch_autoplay(chat.id))
    except Exception as e:
        st["current"] = None
        try:
            await anim_msg.edit_text(
                f"<blockquote>❖ ᴠᴄ ᴇʀʀᴏʀ</blockquote>\n<blockquote>◈ <code>{html.escape(str(e)[:150])}</code></blockquote>",
                parse_mode=ParseMode.HTML,
            )
        except TelegramError:
            pass


async def cmd_pause(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not VC_READY:
        return
    try:
        await VC_CALLS.pause_stream(update.effective_chat.id)
        _get_state(update.effective_chat.id)["paused"] = True
        await update.effective_message.reply_html("<blockquote>❖ ꜱᴛʀᴇᴀᴍ ᴘᴀᴜꜱᴇᴅ</blockquote>")
    except Exception:
        await update.effective_message.reply_html("<blockquote>❖ ɴᴏ ᴀᴄᴛɪᴠᴇ ꜱᴛʀᴇᴀᴍ</blockquote>")


async def cmd_resume(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not VC_READY:
        return
    try:
        await VC_CALLS.resume_stream(update.effective_chat.id)
        _get_state(update.effective_chat.id)["paused"] = False
        await update.effective_message.reply_html("<blockquote>❖ ꜱᴛʀᴇᴀᴍ ʀᴇꜱᴜᴍᴇᴅ</blockquote>")
    except Exception:
        await update.effective_message.reply_html("<blockquote>❖ ɴᴏ ᴘᴀᴜꜱᴇᴅ ꜱᴛʀᴇᴀᴍ</blockquote>")


async def cmd_skip(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not VC_READY:
        return
    cid = update.effective_chat.id
    st = _get_state(cid)
    st["loop"] = False
    await update.effective_message.reply_html("<blockquote>❖ ꜱᴋɪᴘᴘɪɴɢ ᴛᴏ ɴᴇxᴛ ᴛʀᴀᴄᴋ...</blockquote>")
    await _play_next(cid, context.bot)


async def cmd_stop(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not VC_READY:
        return
    cid = update.effective_chat.id
    st = _get_state(cid)
    st["current"] = None
    st["queue"].clear()
    st["loop"] = False
    st["paused"] = False
    if st.get("timer_task"):
        st["timer_task"].cancel()
        st["timer_task"] = None
    try:
        if PYTGCALLS_V2:
            await VC_CALLS.leave_call(cid)
        else:
            await VC_CALLS.leave_group_call(cid)
    except Exception:
        pass
    await update.effective_message.reply_html(f"<blockquote>❖ ꜱᴛᴏᴘᴘᴇᴅ &amp; ǫᴜᴇᴜᴇ ᴄʟᴇᴀʀᴇᴅ • {BRAND}</blockquote>")


async def cmd_queue(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    st = _get_state(update.effective_chat.id)
    if not st["current"]:
        await update.effective_message.reply_html("<blockquote>❖ ǫᴜᴇᴜᴇ ɪꜱ ᴇᴍᴘᴛʏ</blockquote>")
        return
    lines = [f"◈ ɴᴏᴡ : {html.escape(st['current']['title'])}"]
    for i, t in enumerate(list(st["queue"])[:10], 1):
        lines.append(f"  {i}. {html.escape(t['title'])}")
    await update.effective_message.reply_html(
        f"<blockquote>❖ ᴍᴜꜱɪᴄ ǫᴜᴇᴜᴇ • {BRAND}</blockquote>\n<blockquote>" + "\n".join(lines) + "</blockquote>"
    )


async def cmd_np(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cid = update.effective_chat.id
    st = _get_state(cid)
    if not st["current"]:
        await update.effective_message.reply_html("<blockquote>❖ ɴᴏ ᴛʀᴀᴄᴋ ᴘʟᴀʏɪɴɢ</blockquote>")
        return
    sent, is_p = await _send_song_card(context.bot, cid, st["current"])
    st["msg"] = sent
    st["is_photo"] = is_p


async def cmd_loop(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    st = _get_state(update.effective_chat.id)
    st["loop"] = not st["loop"]
    await update.effective_message.reply_html(f"<blockquote>❖ ʟᴏᴏᴘ : {'ᴏɴ' if st['loop'] else 'ᴏꜰꜰ'}</blockquote>")


async def cmd_autoplay(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    st = _get_state(update.effective_chat.id)
    st["autoplay"] = not st["autoplay"]
    await update.effective_message.reply_html(f"<blockquote>❖ ᴀᴜᴛᴏᴘʟᴀʏ : {'ᴏɴ' if st['autoplay'] else 'ᴏꜰꜰ'}</blockquote>")


async def cmd_volume(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not VC_READY or not context.args or not context.args[0].isdigit():
        await update.effective_message.reply_html("<blockquote>❖ ᴜꜱᴀɢᴇ : <code>/volume 100</code> (1-200)</blockquote>")
        return
    vol = max(1, min(200, int(context.args[0])))
    cid = update.effective_chat.id
    _get_state(cid)["volume"] = vol
    try:
        await VC_CALLS.change_volume_call(cid, vol)
        await update.effective_message.reply_html(f"<blockquote>❖ ᴠᴏʟᴜᴍᴇ : {vol}%</blockquote>")
    except Exception as e:
        await update.effective_message.reply_html(f"<blockquote>❖ ᴇʀʀᴏʀ : <code>{html.escape(str(e)[:80])}</code></blockquote>")


async def cb_music(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    _, action, cid_s = query.data.split(":")
    cid = int(cid_s)
    if not VC_READY:
        await query.answer("VC engine offline!", show_alert=True)
        return
    st = _get_state(cid)
    is_photo = bool(query.message and query.message.photo)
    try:
        if action == "noop":
            await query.answer(_timer_label(cid))
            return
        elif action == "close":
            await query.answer("Closed")
            try:
                await query.message.delete()
            except TelegramError:
                pass
            return
        elif action == "pause":
            await VC_CALLS.pause_stream(cid)
            st["paused"] = True
            await query.answer("⏸ Paused")
        elif action == "resume":
            await VC_CALLS.resume_stream(cid)
            st["paused"] = False
            await query.answer("▶ Resumed")
        elif action == "loop":
            st["loop"] = not st["loop"]
            await query.answer(f"↻ Loop: {'ON' if st['loop'] else 'OFF'}")
        elif action == "auto":
            st["autoplay"] = not st["autoplay"]
            await query.answer(f"📻 AutoPlay: {'ON' if st['autoplay'] else 'OFF'}")
        elif action in ("vup", "vdown"):
            st["volume"] = max(20, min(200, st["volume"] + (20 if action == "vup" else -20)))
            try:
                await VC_CALLS.change_volume_call(cid, st["volume"])
            except Exception:
                pass
            await query.answer(f"🔊 Volume: {st['volume']}%")
        elif action == "skip":
            st["loop"] = False
            await query.answer("⏭ Skipping...")
            await _play_next(cid, context.bot)
            return
        elif action == "stop":
            st["current"] = None
            st["queue"].clear()
            st["loop"] = False
            if st.get("timer_task"):
                st["timer_task"].cancel()
                st["timer_task"] = None
            if PYTGCALLS_V2:
                await VC_CALLS.leave_call(cid)
            else:
                await VC_CALLS.leave_group_call(cid)
            await query.answer("⏹ Stopped")
            stop_txt = f"<blockquote>❖ ꜱᴛᴏᴘᴘᴇᴅ • {BRAND}</blockquote>"
            if is_photo:
                await query.edit_message_caption(caption=stop_txt, parse_mode=ParseMode.HTML)
            else:
                await query.edit_message_text(stop_txt, parse_mode=ParseMode.HTML)
            return

        if st["current"] and query.message:
            try:
                await _edit_song_card(query.message, is_photo, cid)
            except BadRequest:
                pass
    except Exception as e:
        await query.answer(f"Error: {str(e)[:80]}", show_alert=True)


# ==============================================================================
#  VC JOIN / LEAVE STATUS UPDATES
# ==============================================================================
async def on_vc_service_msg(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    if not msg:
        return
    if msg.video_chat_started:
        await msg.reply_html(f"<blockquote>❖ ᴠᴏɪᴄᴇ ᴄʜᴀᴛ ꜱᴛᴀʀᴛᴇᴅ • {BRAND}</blockquote>\n<blockquote>◈ ᴜꜱᴇ /play &lt;ꜱᴏɴɢ&gt; ᴛᴏ ꜱᴛᴀʀᴛ ᴍᴜꜱɪᴄ!</blockquote>")
    elif msg.video_chat_ended:
        await msg.reply_html(f"<blockquote>❖ ᴠᴏɪᴄᴇ ᴄʜᴀᴛ ᴇɴᴅᴇᴅ • {BRAND}</blockquote>")
    elif msg.video_chat_participants_invited and msg.video_chat_participants_invited.users:
        names = ", ".join(_mention(u.id, u.first_name) for u in msg.video_chat_participants_invited.users)
        await msg.reply_html(f"<blockquote>❖ ɪɴᴠɪᴛᴇᴅ ᴛᴏ ᴠᴄ</blockquote>\n<blockquote>◈ ᴜꜱᴇʀꜱ : {names}</blockquote>")


# ==============================================================================
#  STARTUP & SHUTDOWN
# ==============================================================================
BOT_COMMANDS = [
    BotCommand("start", "✨ Open Music Bot"),
    BotCommand("play", "🎧 Play MP3 Song in VC"),
    BotCommand("pause", "⏸ Pause Stream"),
    BotCommand("resume", "▶ Resume Stream"),
    BotCommand("skip", "⏭ Skip to Next Song"),
    BotCommand("stop", "⏹ Stop & Leave VC"),
    BotCommand("queue", "📜 View Music Queue"),
    BotCommand("np", "🎵 Now Playing Card"),
    BotCommand("loop", "↻ Toggle Loop"),
    BotCommand("autoplay", "📻 Toggle AutoPlay"),
    BotCommand("volume", "🔊 Set Volume (1-200)"),
    BotCommand("help", "📖 Commands Menu"),
]


async def on_startup(app: Application) -> None:
    global ASSISTANT_CLIENT, VC_CALLS, VC_READY, VC_STATUS_REASON, BOT_USERNAME
    try:
        me = await app.bot.get_me()
        BOT_USERNAME = me.username or ""
        await app.bot.set_my_commands(BOT_COMMANDS)
        await app.bot.set_chat_menu_button(menu_button=MenuButtonCommands())
        await app.bot.set_my_short_description(short_description=BOT_BIO)
    except Exception as e:
        logger.warning("Menu/Bio setup note: %s", e)

    valid_vc = (
        HAS_VC_MUSIC
        and API_ID > 0
        and API_HASH
        and STRING_SESSION
    )
    if valid_vc:
        try:
            ASSISTANT_CLIENT = PyroClient(
                name="wizard_mp3_assistant",
                api_id=API_ID,
                api_hash=API_HASH,
                session_string=STRING_SESSION,
                in_memory=True,
            )
            VC_CALLS = PyTgCalls(ASSISTANT_CLIENT)

            if PYTGCALLS_V2:
                @VC_CALLS.on_update()
                async def _on_v2_update(_, update_ev: Any):
                    tname = type(update_ev).__name__
                    if "StreamEnded" in tname:
                        await _play_next(update_ev.chat_id, app.bot)
                    elif "UpdatedGroupCallParticipant" in tname:
                        try:
                            part = getattr(update_ev, "participant", None)
                            uid = getattr(part, "user_id", None)
                            if uid and ASSISTANT_CLIENT:
                                u_obj = await ASSISTANT_CLIENT.get_users(uid)
                                uname = _mention(uid, u_obj.first_name or "User")
                                left = getattr(part, "left", False)
                                joined = getattr(part, "just_joined", False)
                                if joined:
                                    await app.bot.send_message(
                                        update_ev.chat_id,
                                        f"<blockquote>❖ ᴊᴏɪɴᴇᴅ ᴠᴏɪᴄᴇ ᴄʜᴀᴛ</blockquote>\n<blockquote>◈ ᴜꜱᴇʀ : {uname}</blockquote>",
                                        parse_mode=ParseMode.HTML,
                                    )
                                elif left:
                                    await app.bot.send_message(
                                        update_ev.chat_id,
                                        f"<blockquote>❖ ʟᴇꜰᴛ ᴠᴏɪᴄᴇ ᴄʜᴀᴛ</blockquote>\n<blockquote>◈ ᴜꜱᴇʀ : {uname}</blockquote>",
                                        parse_mode=ParseMode.HTML,
                                    )
                        except Exception:
                            pass
            else:
                @VC_CALLS.on_stream_end()
                async def _on_end(_, update_ev):
                    await _play_next(update_ev.chat_id, app.bot)

            await ASSISTANT_CLIENT.start()
            await VC_CALLS.start()
            VC_READY = True
            VC_STATUS_REASON = "OK"
            logger.info("🎵 %s READY!", BOT_NAME)
        except Exception as e:
            VC_STATUS_REASON = f"{type(e).__name__}: {e}"
            logger.error("❌ VC Assistant error: %s", VC_STATUS_REASON)
            VC_READY = False
    else:
        VC_STATUS_REASON = VC_IMPORT_ERROR or "Missing API_ID / API_HASH / STRING_SESSION"


async def on_shutdown(app: Application) -> None:
    if ASSISTANT_CLIENT and VC_READY:
        try:
            await ASSISTANT_CLIENT.stop()
        except Exception:
            pass


def main() -> None:
    if not BOT_TOKEN:
        print("❌ ERROR: BOT_TOKEN missing!")
        return

    app: Application = (
        ApplicationBuilder()
        .token(BOT_TOKEN)
        .post_init(on_startup)
        .post_shutdown(on_shutdown)
        .build()
    )

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CallbackQueryHandler(cb_ui, pattern=r"^ui:"))

    app.add_handler(CommandHandler("play", cmd_play))
    app.add_handler(CommandHandler("pause", cmd_pause))
    app.add_handler(CommandHandler("resume", cmd_resume))
    app.add_handler(CommandHandler("skip", cmd_skip))
    app.add_handler(CommandHandler(["stop", "end"], cmd_stop))
    app.add_handler(CommandHandler(["queue", "playlist"], cmd_queue))
    app.add_handler(CommandHandler("np", cmd_np))
    app.add_handler(CommandHandler("loop", cmd_loop))
    app.add_handler(CommandHandler("autoplay", cmd_autoplay))
    app.add_handler(CommandHandler("volume", cmd_volume))
    app.add_handler(CallbackQueryHandler(cb_music, pattern=r"^mus:"))

    app.add_handler(
        MessageHandler(
            filters.StatusUpdate.VIDEO_CHAT_STARTED
            | filters.StatusUpdate.VIDEO_CHAT_ENDED
            | filters.StatusUpdate.VIDEO_CHAT_PARTICIPANTS_INVITED,
            on_vc_service_msg,
        )
    )

    logger.info("🚀 %s (%s) STARTING...", BOT_NAME, BRAND)
    app.run_polling(allowed_updates=["message", "callback_query"], drop_pending_updates=True)


if __name__ == "__main__":
    main()
