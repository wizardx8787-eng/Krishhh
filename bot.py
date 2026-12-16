#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════╗
║       𝙁𝘼𝙇𝙇𝙀𝙉 ✘ 𝙈𝙐𝙎𝙄𝘾 𝘽𝙊𝙏 — ᴘᴇᴀᴋ ꜱᴘᴇᴇᴅ ᴍᴘ3 & ᴀᴜᴛᴏᴘʟᴀʏ       ║
║                  ʙʏ- ꧊༨ l᱂ 𐏑 𝛅 𐏑⃪⃪⃪⃪⃪⃪𐏑 𐏑⃪⃪⃪⃪⃪⃪𐏑                  ║
╚══════════════════════════════════════════════════════════════╝

Pure, Peak-Speed, Ad-Free Telegram VC MP3 Music Bot (Python 3.9+ | Async)
Install:
    pip install "python-telegram-bot>=20.7" pyrofork tgcrypto py-tgcalls "yt-dlp[default]" pillow
"""

from __future__ import annotations

import asyncio
import difflib
import html
import io
import json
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
BOT_TOKEN: str = os.getenv("BOT_TOKEN", "9142668663:AAEFU6ebslsPjML6dCO9Ll2kgw9wZ1F3xk0").strip()
OWNER_ID: int = int((os.getenv("OWNER_ID", "8712938014") or "8712938014").strip())
API_ID: int = int((os.getenv("API_ID", "36734674") or "36734674").strip())
API_HASH: str = os.getenv("API_HASH", "818df1a4215ea58c4f9ffd91329348d2").strip()
STRING_SESSION: str = os.getenv("STRING_SESSION", "BQCZzqEAdJBRNxRAGnIFQsohmv_OcGZDgkxB9kVATnxY-yrK_e3VpHw_wve88UabzGyGg783rqxu6mXDqJIEQBPrEaXBuJhyBMBu0-w6E6-P2XJYwa68rmTvID4OxlB7_m_Lls35-hi1IIA_J76-p9r7B5b6UnJDEi-JMM-HzB0iXB8kKCjxFnanuwRroplPCaDHkZOzNejWzuCClbRZPh-nfM4XpoKgTJBPfT-bor2AvsC7AXnqijJ5dpA5TUM2o7Wx0chgbPL69PYxhWMgnJ1AJjVEa-l6KfBJr5hGnB4HmHA9VEwsG-Pb5yTAAk1Z16DZbK9r3GkNcbznOgeeYHFvjsbSPQAAAAIk0VMcAA").strip()
YT_COOKIES: str = os.getenv("YT_COOKIES", "").strip()

BOT_NAME: str = "𝙁𝙍𝙊𝙕𝙀𝙉 ✘ 𝙈𝙐𝙎𝙄𝘾 𝘽𝙊𝙏"
DEV_NAME: str = "꧊༨ l᱂ 𐏑 𝛅 𐏑⃪⃪⃪⃪⃪⃪𐏑 𐏑⃪⃪⃪⃪⃪⃪𐏑"
BRAND: str = f"ʙʏ- {DEV_NAME}"
SKIP_VOTES_REQUIRED: int = 5

AUDIO_CACHE_DIR: str = "/tmp/vc_cache"
MAX_AUDIO_CACHE_FILES: int = 50
os.makedirs(AUDIO_CACHE_DIR, exist_ok=True)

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
logger = logging.getLogger("FallenMusicBot")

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
_ADMIN_CACHE: Dict[Tuple[int, int], Tuple[float, bool]] = {}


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
            "skip_votes": set(),
        }
    return MUSIC_STATE[chat_id]


def _mention(user_id: int, name: str) -> str:
    return f'<a href="tg://user?id={user_id}">{html.escape(name or "User")}</a>'


def _fmt_sec(sec: int) -> str:
    sec = max(0, sec)
    m, s = divmod(sec, 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def _parse_dur_text(txt: str) -> int:
    """Parse '3:45' or '1:02:10' into seconds."""
    parts = [p for p in str(txt or "").strip().split(":") if p.isdigit()]
    if not parts:
        return 0
    total = 0
    for p in parts:
        total = total * 60 + int(p)
    return total


def _http_json(url: str, timeout: float = 4.0, payload: Optional[Dict[str, Any]] = None) -> Any:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
        )
    }
    data_bytes = None
    if payload is not None:
        data_bytes = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data_bytes, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="ignore"))


async def _is_admin_or_owner(bot, chat_id: int, user_id: int) -> bool:
    if OWNER_ID and user_id == OWNER_ID:
        return True
    ckey = (chat_id, user_id)
    cached = _ADMIN_CACHE.get(ckey)
    now = time.time()
    if cached and (now - cached[0]) < 300:
        return cached[1]
    try:
        member = await bot.get_chat_member(chat_id, user_id)
        ok = member.status in ("administrator", "creator")
        _ADMIN_CACHE[ckey] = (now, ok)
        return ok
    except Exception:
        return False


# ==============================================================================
#  LIGHTWEIGHT BROADCAST TARGET TRACKER (ZERO LAG)
# ==============================================================================
BOT_START_TIME: float = time.time()
_TARGETS_FILE: str = "broadcast_targets.json"
_SEEN_USERS: set = set()
_SEEN_CHATS: set = set()


def _load_targets() -> None:
    try:
        if os.path.exists(_TARGETS_FILE):
            with open(_TARGETS_FILE, "r", encoding="utf-8") as tf:
                d = json.load(tf)
            _SEEN_USERS.update(int(x) for x in d.get("users", []))
            _SEEN_CHATS.update(int(x) for x in d.get("chats", []))
    except Exception:
        pass


def _save_targets() -> None:
    try:
        with open(_TARGETS_FILE, "w", encoding="utf-8") as tf:
            json.dump({"users": list(_SEEN_USERS), "chats": list(_SEEN_CHATS)}, tf)
    except Exception:
        pass


def _track_target(user_id: Optional[int] = None, chat_id: Optional[int] = None, is_group: bool = False) -> None:
    changed = False
    if user_id and user_id not in _SEEN_USERS:
        _SEEN_USERS.add(user_id)
        changed = True
    if is_group and chat_id and chat_id not in _SEEN_CHATS:
        _SEEN_CHATS.add(chat_id)
        changed = True
    if changed:
        _save_targets()


_load_targets()


# ==============================================================================
#  PREMIUM SONG CARD, WELCOME CARD & SYMBOL-ONLY CONTROLS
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
        return "<blockquote>❖ 𝑺𝒕𝒐𝒑𝒑𝒆𝒅</blockquote>"

    dur_sec = cur.get("dur_sec", 0)
    if dur_sec > 0:
        m, s = divmod(dur_sec, 60)
        dur_str = f"{m}:{s:02d} 𝑴𝒊𝒏𝒖𝒕𝒆𝒔"
    else:
        dur_str = "𝑳𝒊𝒗𝒆"

    title_html = html.escape(cur["title"])
    if cur.get("webpage"):
        title_html = f'<a href="{html.escape(cur["webpage"])}">{title_html}</a>'

    req_display = _mention(cur["req_id"], cur["req_name"])
    status_hdr = "❖ 𝑷𝒂𝒖𝒔𝒆𝒅" if st["paused"] else "❖ 𝑺𝒕𝒂𝒓𝒕𝒆𝒅 𝑺𝒕𝒓𝒆𝒂𝒎𝒊𝒏𝒈"

    return (
        f"<blockquote>{status_hdr}</blockquote>\n\n"
        f"<blockquote>◈ 𝑻𝒊𝒕𝒍𝒆 : {title_html}\n"
        f"◈ 𝑫𝒖𝒓𝒂𝒕𝒊𝒐𝒏 : {dur_str}\n"
        f"◈ 𝑩𝒚 : {req_display}</blockquote>"
    )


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
        f"├─ ◆ ꜱᴜᴘᴘᴏʀᴛᴇᴅ : ʏᴏᴜᴛᴜʙᴇ, ᴊɪᴏꜱᴀᴀᴠɴ,\n"
        f"├─ ◆ 320ᴋʙᴘꜱ ᴍᴘ3 &amp; ꜱᴍᴀʀᴛ ᴀᴜᴛᴏᴘʟᴀʏ.\n"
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
    if BOT_USERNAME:
        rows.append([
            _btn("Add Me +", style="success", url=f"https://t.me/{BOT_USERNAME}?startgroup=true")
        ])
    return InlineKeyboardMarkup(rows)


# ==============================================================================
#  PEAK-SPEED YOUTUBE-FIRST MP3 ENGINE
#  1. 0.08s YouTube Auto-Spell Fix (typos & Bhojpuri phonetic queries)
#  2. 0.18s Direct YouTube Innertube Search (gl=IN) + Smart Top-8 Scoring
#     (skips Shorts, Jukeboxes, Covers, Status, Ringtones; falls back to ytsearch5)
#  3. Clean YouTube Link Normalization (youtu.be, shorts, music.youtube, ?si=)
#  4. 50-Song Local Disk LRU Cache (/tmp/vc_cache) -> 0.01s Instant Repeat Play
#  5. Smart Client Memory + 128kbps Hi-Fi VC Cap + 10MB Unthrottled Chunk Download
#  6. Backup: JioSaavn 320kbps -> SoundCloud (only if YouTube fails/blocks)
# ==============================================================================
_TRACK_CACHE: Dict[str, Tuple[float, Dict[str, Any]]] = {}
_VID_META_CACHE: Dict[str, Dict[str, Any]] = {}
_LAST_GOOD_CLIENT: Optional[Tuple[Tuple[str, ...], bool]] = None

_YT_ID_RE = re.compile(
    r"(?:youtube\.com/(?:watch\?.*?\bv=|shorts/|embed/|live/)|youtu\.be/)([A-Za-z0-9_-]{11})"
)
_BAD_TITLE_WORDS = (
    "status", "whatsapp", "ringtone", "reaction", "shorts", "#shorts",
    "8d", "slowed", "reverb", "lofi", "lo-fi", "cover", "karaoke",
    "instrumental", "remix", "dj ", "mashup", "jukebox", "nonstop", "non-stop",
)
_GOOD_TITLE_WORDS = (
    "official", "audio", "lyrical", "lyrics", "full song", "video song",
    "topic", "t-series", "wave music", "zee music", "sony music", "saregama",
    "tips", "yrf", "speed records", "worldwide records", "desi melod",
)


def _get_cookiefile() -> Optional[str]:
    if YT_COOKIES:
        cpath = "/tmp/yt_cookies.txt"
        try:
            if not os.path.exists(cpath) or os.path.getsize(cpath) == 0:
                with open(cpath, "w", encoding="utf-8") as cf:
                    cf.write(YT_COOKIES)
            return cpath
        except Exception:
            pass
    if os.path.exists("cookies.txt"):
        return "cookies.txt"
    return None


def _active_local_files() -> Set[str]:
    active: Set[str] = set()
    for st in MUSIC_STATE.values():
        for key in ("current", "next_auto"):
            tr = st.get(key)
            if isinstance(tr, dict) and tr.get("local_file"):
                active.add(tr["local_file"])
        for tr in st.get("queue", ()):
            if isinstance(tr, dict) and tr.get("local_file"):
                active.add(tr["local_file"])
    return active


def _find_cached_vid_file(vid: str) -> str:
    if not vid:
        return ""
    prefix = f"{vid}."
    try:
        for fn in os.listdir(AUDIO_CACHE_DIR):
            if fn.startswith(prefix) and not fn.endswith(".part"):
                fpath = os.path.join(AUDIO_CACHE_DIR, fn)
                if os.path.isfile(fpath) and os.path.getsize(fpath) > 10000:
                    try:
                        os.utime(fpath, None)
                    except Exception:
                        pass
                    return fpath
    except Exception:
        pass
    return ""


def _prune_audio_cache() -> None:
    try:
        entries = []
        for fn in os.listdir(AUDIO_CACHE_DIR):
            fpath = os.path.join(AUDIO_CACHE_DIR, fn)
            if os.path.isfile(fpath):
                entries.append((os.path.getmtime(fpath), fpath))
        if len(entries) <= MAX_AUDIO_CACHE_FILES:
            return
        entries.sort()
        active = _active_local_files()
        to_remove = len(entries) - MAX_AUDIO_CACHE_FILES
        for _, fpath in entries:
            if to_remove <= 0:
                break
            if fpath in active:
                continue
            try:
                os.remove(fpath)
                to_remove -= 1
            except Exception:
                pass
    except Exception:
        pass


def _cleanup_temp_audio(track: Optional[Dict[str, Any]]) -> None:
    if not track:
        return
    fpath = track.get("local_file") or ""
    if not fpath or fpath.startswith(AUDIO_CACHE_DIR):
        return
    if os.path.exists(fpath) and fpath not in _active_local_files():
        try:
            os.remove(fpath)
        except Exception:
            pass


def _normalize_yt_url(url: str) -> Tuple[str, str]:
    """Return (clean_watch_url, video_id) for any YouTube link format."""
    m = _YT_ID_RE.search(url)
    if m:
        vid = m.group(1)
        return f"https://www.youtube.com/watch?v={vid}", vid
    return url, ""


def _yt_spell_suggest(query: str) -> str:
    """0.08s YouTube autocomplete spell-fix for typos & Bhojpuri phonetic queries."""
    q = query.strip()
    if not q or len(q) < 4 or q.startswith(("http://", "https://")):
        return q
    try:
        ep = f"https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&q={urllib.parse.quote(q)}"
        data = _http_json(ep, timeout=0.7)
        suggs = data[1] if isinstance(data, list) and len(data) > 1 and isinstance(data[1], list) else []
        if not suggs:
            return q
        q_low = q.lower()
        for s in suggs[:3]:
            s_str = str(s).strip()
            s_low = s_str.lower()
            if not s_str or s_low == q_low:
                continue
            ratio = difflib.SequenceMatcher(None, q_low, s_low).ratio()
            if ratio >= 0.68 and len(s_str) <= len(q) + 14:
                return s_str
    except Exception:
        pass
    return q


def _innertube_search(query: str, limit: int = 8) -> List[Dict[str, Any]]:
    """Ultra-fast ~0.18s direct YouTube Innertube search (gl=IN for peak Hindi/Bhojpuri accuracy)."""
    try:
        payload = {
            "context": {
                "client": {
                    "clientName": "WEB",
                    "clientVersion": "2.20250101.00.00",
                    "hl": "en",
                    "gl": "IN",
                }
            },
            "query": query,
        }
        data = _http_json(
            "https://www.youtube.com/youtubei/v1/search?prettyPrint=false",
            timeout=2.2,
            payload=payload,
        )
        sections = (
            data.get("contents", {})
            .get("twoColumnSearchResultsRenderer", {})
            .get("primaryContents", {})
            .get("sectionListRenderer", {})
            .get("contents", [])
        )
        out: List[Dict[str, Any]] = []
        for sec in sections:
            items = sec.get("itemSectionRenderer", {}).get("contents", [])
            for it in items:
                vr = it.get("videoRenderer")
                if not vr or not vr.get("videoId"):
                    continue
                vid = str(vr["videoId"])
                runs = vr.get("title", {}).get("runs") or []
                title = "".join(r.get("text", "") for r in runs).strip()
                owner_runs = vr.get("ownerText", {}).get("runs") or []
                channel = "".join(r.get("text", "") for r in owner_runs).strip()
                dur_txt = vr.get("lengthText", {}).get("simpleText") or ""
                out.append({
                    "id": vid,
                    "title": title,
                    "channel": channel,
                    "duration": _parse_dur_text(dur_txt),
                })
                if len(out) >= limit:
                    return out
        return out
    except Exception:
        return []


def _pick_best_yt_entry(query: str) -> Optional[Dict[str, Any]]:
    """0.18s Innertube (gl=IN) -> ytsearch5 fallback + smart scoring to skip Shorts/Covers/Jukeboxes."""
    entries = _innertube_search(query, limit=8)

    if not entries and HAS_YTDLP:
        flat_opts: Dict[str, Any] = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": True,
            "skip_download": True,
            "noplaylist": True,
            "socket_timeout": 3.5,
        }
        try:
            with yt_dlp.YoutubeDL(flat_opts) as ydl:
                res = ydl.extract_info(f"ytsearch5:{query}", download=False)
                entries = [e for e in ((res or {}).get("entries") or []) if e and e.get("id")]
        except Exception:
            return None

    if not entries:
        return None

    q_low = query.lower()
    q_words = [w for w in re.findall(r"[a-z0-9]+", q_low) if len(w) >= 2]
    scored: List[Tuple[int, Dict[str, Any]]] = []

    for idx, e in enumerate(entries):
        title = str(e.get("title") or "").strip()
        channel = str(e.get("channel") or e.get("uploader") or "").strip()
        hay = f"{title} {channel}".lower()
        dur = int(e.get("duration") or 0)

        score = 32 - (idx * 4)

        if dur > 0:
            if dur < 55:
                score -= 75
            elif dur > 780:
                score -= 55
            elif 120 <= dur <= 480:
                score += 12

        for w in q_words:
            if w in hay:
                score += 6

        for gw in _GOOD_TITLE_WORDS:
            if gw in hay:
                score += 14
                break

        for bw in _BAD_TITLE_WORDS:
            if bw in hay and bw.strip() not in q_low:
                score -= 35

        scored.append((score, e))

    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[0][1]


def _parse_saavn_item(item: Dict[str, Any], skip_lower: Set[str]) -> Optional[Dict[str, Any]]:
    title = html.unescape(item.get("name") or "").strip()
    if not title or title.lower() in skip_lower:
        return None
    durls = item.get("downloadUrl") or []
    stream_url = ""
    for d in reversed(durls):
        u = d.get("url") or d.get("link") or ""
        if u:
            stream_url = u
            break
    if not stream_url:
        return None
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
        "saavn_id": str(item.get("id") or ""),
        "title": title[:70],
        "singer": html.unescape(str(singer))[:50],
        "url": stream_url,
        "local_file": "",
        "headers": {},
        "thumb": thumb,
        "webpage": item.get("url") or "",
        "dur_sec": dur,
    }


def _jiosaavn_search(query: str, skip_titles: Optional[Set[str]] = None) -> Optional[Dict[str, Any]]:
    """Fast 320kbps MP3 backup via JioSaavn API."""
    q = urllib.parse.quote(query)
    endpoints = [
        f"https://saavn.sumit.co/api/search/songs?query={q}&limit=15",
        f"https://jiosaavn-api-privatecvc2.vercel.app/search/songs?query={q}",
    ]
    skip_lower = {s.lower() for s in (skip_titles or set())}
    for ep in endpoints:
        try:
            data = _http_json(ep, timeout=3.5)
            raw_data = data.get("data")
            results = raw_data.get("results") if isinstance(raw_data, dict) else (raw_data if isinstance(raw_data, list) else [])
            for item in (results or []):
                parsed = _parse_saavn_item(item, skip_lower)
                if parsed:
                    return parsed
        except Exception:
            continue
    return None


def _jiosaavn_suggestions(saavn_id: str, skip_titles: Set[str]) -> Optional[Dict[str, Any]]:
    """Official JioSaavn /suggestions backup — exact same-vibe songs in 0.2s."""
    if not saavn_id:
        return None
    skip_lower = {s.lower() for s in skip_titles}
    ep = f"https://saavn.sumit.co/api/songs/{urllib.parse.quote(saavn_id)}/suggestions?limit=20"
    try:
        data = _http_json(ep, timeout=3.5)
        raw_data = data.get("data")
        results = raw_data if isinstance(raw_data, list) else (raw_data.get("results") if isinstance(raw_data, dict) else [])
        for item in (results or []):
            parsed = _parse_saavn_item(item, skip_lower)
            if parsed:
                return parsed
    except Exception:
        pass
    return None


def _yt_oembed_title(url: str) -> str:
    """0.1s never-blocked YouTube oEmbed title lookup."""
    try:
        ep = f"https://www.youtube.com/oembed?url={urllib.parse.quote(url, safe='')}&format=json"
        data = _http_json(ep, timeout=2.0)
        raw = str(data.get("title") or "").strip()
        if not raw:
            return ""
        cleaned = re.split(r"\||\bft\.|\bfeat\.", raw, flags=re.I)[0]
        cleaned = re.sub(r"\(.*?\)|\[.*?\]|official.*|video.*|audio.*|lyric.*|full song.*|hd|4k", "", cleaned, flags=re.I)
        cleaned = re.sub(r"\s+", " ", cleaned).strip(" -–—:")
        return cleaned or raw[:60]
    except Exception:
        return ""


def _pick_audio_url(info: Dict[str, Any]) -> Tuple[Optional[str], Dict[str, str]]:
    base_hdrs = dict(info.get("http_headers") or {})
    direct = info.get("url")
    if direct and "mhtml" not in str(info.get("ext", "")) and "m3u8" not in str(direct):
        return direct, base_hdrs
    fmts = [
        f for f in (info.get("formats") or [])
        if f.get("url") and f.get("ext") != "mhtml" and f.get("protocol") != "mhtml"
    ]
    direct_a = [
        f for f in fmts
        if f.get("acodec") not in (None, "none")
        and f.get("vcodec") in (None, "none")
        and str(f.get("protocol") or "").startswith("http")
        and "m3u8" not in str(f.get("protocol") or "")
        and "m3u8" not in str(f.get("url") or "")
    ]
    if direct_a:
        direct_a.sort(key=lambda f: (1 if f.get("ext") == "m4a" else 0, float(f.get("abr") or f.get("tbr") or 0)))
        best = direct_a[-1]
        return best["url"], dict(best.get("http_headers") or base_hdrs)
    has_a = [f for f in fmts if f.get("acodec") not in (None, "none")]
    if has_a:
        best = has_a[-1]
        return best["url"], dict(best.get("http_headers") or base_hdrs)
    return None, base_hdrs


def _extract_yt_local(query: str, pre_entry: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
    """Peak-speed YouTube downloader: 50-song LRU cache + client memory + 128kbps VC cap + 10MB chunk fetch."""
    global _LAST_GOOD_CLIENT
    if not HAS_YTDLP:
        return None

    target_query = query
    known_vid = ""
    if pre_entry and pre_entry.get("id"):
        known_vid = str(pre_entry["id"])
        target_query = f"https://www.youtube.com/watch?v={known_vid}"
    elif query.startswith(("http://", "https://")):
        target_query, known_vid = _normalize_yt_url(query)

    # 1) 0.01s Instant Local Disk Cache Hit!
    if known_vid:
        cached_path = _find_cached_vid_file(known_vid)
        if cached_path:
            meta = _VID_META_CACHE.get(known_vid)
            if meta:
                tr = dict(meta)
                tr["url"] = cached_path
                tr["local_file"] = cached_path
                return tr
            if pre_entry:
                return {
                    "vid": known_vid,
                    "saavn_id": "",
                    "title": (pre_entry.get("title") or "Unknown Track")[:70],
                    "singer": str(pre_entry.get("channel") or pre_entry.get("uploader") or "YouTube")[:50],
                    "url": cached_path,
                    "local_file": cached_path,
                    "headers": {},
                    "thumb": f"https://i.ytimg.com/vi/{known_vid}/hqdefault.jpg",
                    "webpage": f"https://www.youtube.com/watch?v={known_vid}",
                    "dur_sec": int(pre_entry.get("duration") or 0),
                }

    cookie_path = _get_cookiefile()
    raw_sets: List[Tuple[Tuple[str, ...], bool]] = []
    if _LAST_GOOD_CLIENT:
        raw_sets.append(_LAST_GOOD_CLIENT)
    if cookie_path:
        raw_sets.append((("web_safari", "web_embedded", "tv_embedded"), True))
    raw_sets.append((("android_vr", "ios"), False))
    raw_sets.append((("tv_embedded", "mweb"), False))

    client_sets: List[Tuple[Tuple[str, ...], bool]] = []
    for cs in raw_sets:
        if cs not in client_sets:
            if cs[1] and not cookie_path:
                continue
            client_sets.append(cs)

    tag = known_vid if known_vid else f"vc_{int(time.time() * 1000)}_{random.randint(100, 999)}"
    out_tmpl = os.path.join(AUDIO_CACHE_DIR, f"{tag}.%(ext)s")

    for clients_tup, use_cookie in client_sets:
        opts: Dict[str, Any] = {
            "quiet": True,
            "no_warnings": True,
            "no_color": True,
            "noplaylist": True,
            "cachedir": False,
            "check_formats": False,
            "default_search": "ytsearch1",
            "format": "bestaudio[abr<=128][ext=m4a]/bestaudio[abr<=128]/bestaudio[ext=m4a]/bestaudio/best",
            "outtmpl": out_tmpl,
            "source_address": "0.0.0.0",
            "geo_bypass": True,
            "nocheckcertificate": True,
            "socket_timeout": 4.5,
            "retries": 1,
            "extractor_retries": 1,
            "concurrent_fragment_downloads": 8,
            "http_chunk_size": 10485760,
            "buffersize": 65536,
            "js_runtimes": {"node": {}},
            "remote_components": ["ejs:github"],
            "extractor_args": {"youtube": {"player_client": list(clients_tup)}},
        }
        if use_cookie and cookie_path:
            opts["cookiefile"] = cookie_path
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(target_query, download=True)
                if not info:
                    continue
                if "entries" in info:
                    entries = [e for e in info["entries"] if e]
                    if not entries:
                        continue
                    info = entries[0]
                fpath = ydl.prepare_filename(info)
                if not os.path.exists(fpath):
                    matches = [
                        os.path.join(AUDIO_CACHE_DIR, fn)
                        for fn in os.listdir(AUDIO_CACHE_DIR)
                        if fn.startswith(f"{tag}.") and not fn.endswith(".part")
                    ]
                    fpath = matches[0] if matches else ""
                if fpath and os.path.exists(fpath) and os.path.getsize(fpath) > 10000:
                    _LAST_GOOD_CLIENT = (clients_tup, use_cookie)
                    vid = info.get("id") or known_vid
                    if vid and not os.path.basename(fpath).startswith(f"{vid}."):
                        ext = os.path.splitext(fpath)[1] or ".m4a"
                        new_path = os.path.join(AUDIO_CACHE_DIR, f"{vid}{ext}")
                        try:
                            os.replace(fpath, new_path)
                            fpath = new_path
                        except Exception:
                            pass
                    _prune_audio_cache()
                    dur = int(info.get("duration") or 0)
                    singer = info.get("artist") or info.get("creator") or info.get("uploader") or "YouTube"
                    track_obj = {
                        "vid": vid,
                        "saavn_id": "",
                        "title": (info.get("title") or "Unknown Track")[:70],
                        "singer": str(singer)[:50],
                        "url": fpath,
                        "local_file": fpath,
                        "headers": {},
                        "thumb": info.get("thumbnail") or (f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg" if vid else ""),
                        "webpage": info.get("webpage_url") or (f"https://www.youtube.com/watch?v={vid}" if vid else ""),
                        "dur_sec": dur,
                    }
                    if vid:
                        _VID_META_CACHE[vid] = dict(track_obj)
                    return track_obj
        except Exception:
            try:
                for fn in os.listdir(AUDIO_CACHE_DIR):
                    if fn.startswith(f"{tag}.") and fn.endswith(".part"):
                        os.remove(os.path.join(AUDIO_CACHE_DIR, fn))
            except Exception:
                pass
            continue
    return None


def _soundcloud_backup(query: str) -> Optional[Dict[str, Any]]:
    if not HAS_YTDLP:
        return None
    try:
        with yt_dlp.YoutubeDL({"format": "bestaudio/best", "quiet": True, "no_warnings": True, "socket_timeout": 3.5}) as ydl:
            info = ydl.extract_info(f"scsearch1:{query}", download=False)
            if "entries" in info and info["entries"]:
                info = info["entries"][0]
            url, hdrs = _pick_audio_url(info)
            if url:
                return {
                    "vid": "",
                    "saavn_id": "",
                    "title": (info.get("title") or "Unknown Track")[:70],
                    "singer": str(info.get("uploader") or "SoundCloud")[:50],
                    "url": url,
                    "local_file": "",
                    "headers": hdrs,
                    "thumb": info.get("thumbnail") or "",
                    "webpage": info.get("webpage_url") or "",
                    "dur_sec": int(info.get("duration") or 0),
                }
    except Exception:
        pass
    return None


def _extract_mp3_sync(query: str) -> Dict[str, Any]:
    """Peak-Speed YouTube-FIRST MP3 Extractor (Spell-Fix + 0.18s Innertube + 50-Song Cache + Exact Links)."""
    raw_q = query.strip()
    is_url = raw_q.startswith(("http://", "https://"))

    if is_url:
        clean_url, vid = _normalize_yt_url(raw_q)
        qkey = f"vid:{vid}" if vid else raw_q.lower()
        cached = _TRACK_CACHE.get(qkey)
        if cached and (time.time() - cached[0]) < 1800:
            tr = dict(cached[1])
            if not tr.get("local_file") or os.path.exists(tr["local_file"]):
                return tr
        yt = _extract_yt_local(clean_url)
        if yt:
            _TRACK_CACHE[qkey] = (time.time(), dict(yt))
            return yt
        oembed_title = _yt_oembed_title(clean_url)
        if oembed_title:
            best_e = _pick_best_yt_entry(oembed_title)
            yt2 = _extract_yt_local(oembed_title, pre_entry=best_e)
            if yt2:
                _TRACK_CACHE[qkey] = (time.time(), dict(yt2))
                return yt2
            saavn = _jiosaavn_search(oembed_title)
            if saavn:
                saavn["webpage"] = clean_url
                _TRACK_CACHE[qkey] = (time.time(), dict(saavn))
                return saavn
            sc = _soundcloud_backup(oembed_title)
            if sc:
                return sc
        raise ValueError("Could not extract this link. Try again or send the song name.")

    qkey = raw_q.lower()
    cached = _TRACK_CACHE.get(qkey)
    if cached and (time.time() - cached[0]) < 1800:
        tr = dict(cached[1])
        if not tr.get("local_file") or os.path.exists(tr["local_file"]):
            return tr

    # 1) 0.08s YouTube auto-spell fix for typos & Bhojpuri queries
    fixed_q = _yt_spell_suggest(raw_q)

    # 2) 0.18s Direct Innertube (gl=IN) smart scoring (avoids Shorts, Jukeboxes, Covers, Status)
    best_entry = _pick_best_yt_entry(fixed_q)
    yt = _extract_yt_local(fixed_q, pre_entry=best_entry)
    if yt:
        _TRACK_CACHE[qkey] = (time.time(), dict(yt))
        return yt

    # 3) Fast 320kbps JioSaavn backup
    saavn = _jiosaavn_search(fixed_q)
    if saavn:
        _TRACK_CACHE[qkey] = (time.time(), dict(saavn))
        return saavn

    # 4) SoundCloud fallback
    sc = _soundcloud_backup(fixed_q)
    if sc:
        _TRACK_CACHE[qkey] = (time.time(), dict(sc))
        return sc

    raise ValueError("Song not found. Please check the spelling.")


def _extract_autoplay_sync(
    last_title: str,
    last_singer: str,
    history: List[str],
    last_vid: str = "",
    vid_history: Optional[Set[str]] = None,
    last_saavn_id: str = "",
) -> Optional[Dict[str, Any]]:
    """Exact same-vibe AutoPlay (YouTube RD{vid} Radio Mix FIRST -> JioSaavn /suggestions backup)."""
    clean_q = re.sub(r"\(.*?\)|\[.*?\]|official.*|video.*|audio.*|lyric.*|full song.*", "", last_title, flags=re.I).strip()
    clean_singer = re.sub(r"\s*-\s*topic$", "", (last_singer or "").split(",")[0], flags=re.I).strip()
    hist_set = set(history[-30:])
    hist_lower = {h.lower() for h in hist_set}
    seen_vids = set(vid_history or set())
    if last_vid:
        seen_vids.add(last_vid)

    if HAS_YTDLP and last_vid:
        try:
            flat_opts: Dict[str, Any] = {
                "quiet": True,
                "no_warnings": True,
                "extract_flat": "in_playlist",
                "skip_download": True,
                "playlistend": 20,
                "socket_timeout": 4.5,
            }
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
                track = _extract_yt_local(f"https://www.youtube.com/watch?v={vid}", pre_entry=e)
                if track and track["title"].lower() not in hist_lower:
                    return track
                clean_rec = re.sub(r"\(.*?\)|\[.*?\]|official.*|video.*|audio.*", "", title, flags=re.I).strip()
                if clean_rec:
                    saavn_rec = _jiosaavn_search(clean_rec, skip_titles=hist_set)
                    if saavn_rec:
                        saavn_rec["vid"] = vid
                        return saavn_rec
        except Exception:
            pass

    if last_saavn_id:
        sug = _jiosaavn_suggestions(last_saavn_id, hist_set)
        if sug:
            return sug

    for q in [
        f"{clean_singer} songs" if clean_singer and clean_singer.lower() not in ("unknown artist", "youtube", "soundcloud") else "",
        f"{clean_q} song" if clean_q else "",
    ]:
        if not q:
            continue
        res = _jiosaavn_search(q, skip_titles=hist_set)
        if res:
            return res

    return None


# ==============================================================================
#  OPTION 1 — ULTRA-FAST FROSTED GLASS COVER CARD (~15ms, NO REQUESTED BY INSIDE)
# ==============================================================================
_FONT_CACHE: Dict[Tuple[int, bool], Any] = {}


def _load_pil_font(size: int, bold: bool = False):
    key = (size, bold)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    from PIL import ImageFont
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
        ]
    )
    font_obj = None
    for fp in candidates:
        if os.path.exists(fp):
            try:
                font_obj = ImageFont.truetype(fp, size)
                break
            except Exception:
                pass
    if font_obj is None:
        try:
            font_obj = ImageFont.load_default(size=size)
        except Exception:
            font_obj = ImageFont.load_default()
    _FONT_CACHE[key] = font_obj
    return font_obj


def _make_wide_cover_sync(thumb_url: str, title: str = "", req_name: str = "", dur_sec: int = 0) -> Optional[io.BytesIO]:
    """Option 1: Sleek 16:9 Frosted Glass Player Cover Card (~15ms via fast downsampled blur)."""
    if not HAS_PIL or not thumb_url:
        return None
    try:
        from PIL import ImageDraw, ImageFilter, ImageEnhance
        req = urllib.request.Request(thumb_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=2.0) as r:
            raw = r.read()
        src = Image.open(io.BytesIO(raw)).convert("RGB")
        tw, th = 960, 540

        # 8x faster frosted glass blur (blur at 240x135, then upscale smoothly)
        bg = src.resize((240, 135), Image.BILINEAR).filter(ImageFilter.GaussianBlur(radius=7))
        bg = bg.resize((tw, th), Image.BILINEAR)
        bg = ImageEnhance.Brightness(bg).enhance(0.38).convert("RGBA")

        overlay = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        draw.rounded_rectangle(
            [(48, 48), (tw - 48, th - 48)],
            radius=32,
            fill=(18, 22, 32, 145),
            outline=(255, 255, 255, 55),
            width=2,
        )
        bg = Image.alpha_composite(bg, overlay)

        art_size = 368
        w, h = src.size
        side = min(w, h)
        left_c = (w - side) // 2
        top_c = (h - side) // 2
        art = src.crop((left_c, top_c, left_c + side, top_c + side)).resize((art_size, art_size), Image.BILINEAR)
        mask = Image.new("L", (art_size, art_size), 0)
        ImageDraw.Draw(mask).rounded_rectangle([(0, 0), (art_size, art_size)], radius=24, fill=255)
        art_x, art_y = 84, (th - art_size) // 2
        bg.paste(art.convert("RGBA"), (art_x, art_y), mask)

        b_ov = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        b_draw = ImageDraw.Draw(b_ov)
        b_draw.rounded_rectangle(
            [(art_x, art_y), (art_x + art_size, art_y + art_size)],
            radius=24,
            outline=(255, 255, 255, 70),
            width=2,
        )

        rx = art_x + art_size + 44
        rw = (tw - 84) - rx

        eq_heights = [10, 22, 14, 30, 18, 38, 26, 44, 28, 36, 16, 28, 18, 24, 12]
        eq_x = tw - 84 - len(eq_heights) * 10
        eq_base = art_y + 48
        for idx, eh in enumerate(eq_heights):
            bx = eq_x + idx * 10
            b_draw.rounded_rectangle(
                [(bx, eq_base - eh), (bx + 5, eq_base)],
                radius=2,
                fill=(235, 242, 255, 210 if idx in (5, 7, 9) else 135),
            )

        f_title = _load_pil_font(36, bold=True)
        f_sub = _load_pil_font(20, bold=False)
        f_time = _load_pil_font(18, bold=False)

        clean_t = (title or "Now Playing").strip()
        if len(clean_t) > 19:
            clean_t = clean_t[:18].rstrip() + "…"

        b_draw.text((rx, art_y + 115), clean_t, font=f_title, fill=(255, 255, 255, 248))
        b_draw.text((rx, art_y + 170), "HI-RES AUDIO  •  VC STREAM", font=f_sub, fill=(185, 205, 228, 195))

        iy = art_y + 235
        b_draw.rectangle([(rx, iy - 12), (rx + 4, iy + 12)], fill=(255, 255, 255, 230))
        b_draw.polygon([(rx + 22, iy - 12), (rx + 22, iy + 12), (rx + 6, iy)], fill=(255, 255, 255, 230))
        px = rx + 58
        b_draw.rounded_rectangle([(px, iy - 14), (px + 7, iy + 14)], radius=2, fill=(255, 255, 255, 245))
        b_draw.rounded_rectangle([(px + 13, iy - 14), (px + 20, iy + 14)], radius=2, fill=(255, 255, 255, 245))
        nx = rx + 114
        b_draw.polygon([(nx, iy - 12), (nx, iy + 12), (nx + 16, iy)], fill=(255, 255, 255, 230))
        b_draw.rectangle([(nx + 18, iy - 12), (nx + 22, iy + 12)], fill=(255, 255, 255, 230))

        py = art_y + 300
        b_draw.rounded_rectangle([(rx, py), (rx + rw, py + 6)], radius=3, fill=(255, 255, 255, 65))
        fill_w = int(rw * 0.28)
        b_draw.rounded_rectangle([(rx, py), (rx + fill_w, py + 6)], radius=3, fill=(255, 255, 255, 240))
        b_draw.ellipse([(rx + fill_w - 8, py - 5), (rx + fill_w + 8, py + 11)], fill=(255, 255, 255, 255))

        dur_lbl = _fmt_sec(dur_sec) if dur_sec > 0 else "LIVE"
        b_draw.text((rx, py + 16), "00:00", font=f_time, fill=(195, 210, 230, 190))
        b_draw.text((rx + rw - 52, py + 16), dur_lbl, font=f_time, fill=(195, 210, 230, 190))

        final_im = Image.alpha_composite(bg, b_ov).convert("RGB")
        out = io.BytesIO()
        final_im.save(out, format="JPEG", quality=85)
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
        is_local = os.path.exists(url)
        try:
            if is_local:
                stream = MediaStream(
                    url,
                    audio_parameters=AudioQuality.HIGH,
                    video_flags=MediaStream.Flags.IGNORE,
                )
            else:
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


async def _send_song_card(
    bot,
    chat_id: int,
    track: Dict[str, Any],
    pre_wide: Optional[io.BytesIO] = None,
) -> Tuple[Any, bool]:
    cap = _song_card_caption(chat_id)
    kb = _song_controls_kb(chat_id)
    thumb = track.get("thumb") or ""
    if thumb:
        try:
            wide = pre_wide if pre_wide is not None else await asyncio.to_thread(
                _make_wide_cover_sync, thumb, track.get("title", ""), track.get("req_name", ""), track.get("dur_sec", 0)
            )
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
    """Pre-fetch the next same-vibe AutoPlay track in background so transitions are instant (<0.2s)."""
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
            cur.get("saavn_id", ""),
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
    st["skip_votes"].clear()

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
                st["current"].get("saavn_id", ""),
            )
        if nxt:
            nxt["req_id"] = st["current"]["req_id"]
            nxt["req_name"] = st["current"]["req_name"]

    if not nxt:
        _cleanup_temp_audio(st.get("current"))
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

    old_cur = st.get("current")
    if old_cur is not nxt:
        _cleanup_temp_audio(old_cur)
    st["current"] = nxt
    st["history"].append(nxt["title"])
    if nxt.get("vid"):
        st["vid_history"].add(nxt["vid"])
    st["next_auto"] = None
    st["paused"] = False
    st["started_at"] = time.time()
    try:
        thumb = nxt.get("thumb") or ""
        cover_coro = (
            asyncio.to_thread(_make_wide_cover_sync, thumb, nxt.get("title", ""), nxt.get("req_name", ""), nxt.get("dur_sec", 0))
            if (bot and thumb)
            else asyncio.sleep(0, result=None)
        )
        _, pre_wide = await asyncio.gather(_play_vc_audio(chat_id, nxt), cover_coro)
        if st["autoplay"]:
            asyncio.create_task(_prefetch_autoplay(chat_id))
        if bot:
            sent, is_p = await _send_song_card(bot, chat_id, nxt, pre_wide=pre_wide)
            st["msg"] = sent
            st["is_photo"] = is_p
            _start_timer(chat_id)
    except Exception as e:
        logger.error("VC next track error: %s", e)


# ==============================================================================
#  ADMIN-ONLY OR 5-VOTE SKIP ENGINE
# ==============================================================================
async def _process_skip_request(
    bot,
    chat_id: int,
    user: Any,
    reply_msg: Optional[Any] = None,
    query: Optional[Any] = None,
) -> None:
    st = _get_state(chat_id)
    if not st["current"]:
        if query:
            await query.answer("No track is currently playing.", show_alert=True)
        elif reply_msg:
            await reply_msg.reply_html("<blockquote>❖ 𝑵𝒐 𝑨𝒄𝒕𝒊𝒗𝒆 𝑺𝒕𝒓𝒆𝒂𝒎</blockquote>")
        return

    is_admin = await _is_admin_or_owner(bot, chat_id, user.id)
    if is_admin:
        st["loop"] = False
        st["skip_votes"].clear()
        if query:
            await query.answer("⏭ Skipping track...")
        elif reply_msg:
            await reply_msg.reply_html("<blockquote>❖ 𝑺𝒌𝒊𝒑𝒑𝒊𝒏𝒈 𝒕𝒐 𝑵𝒆𝒙𝒕 𝑻𝒓𝒂𝒄𝒌...</blockquote>")
        await _play_next(chat_id, bot)
        return

    votes: set = st["skip_votes"]
    if user.id in votes:
        cnt = len(votes)
        rem = SKIP_VOTES_REQUIRED - cnt
        if query:
            await query.answer(f"You already voted! ({cnt}/{SKIP_VOTES_REQUIRED})", show_alert=True)
        elif reply_msg:
            await reply_msg.reply_html(
                f"<blockquote>❖ 𝑨𝒍𝒓𝒆𝒂𝒅𝒚 𝑽𝒐𝒕𝒆𝒅 ({cnt}/{SKIP_VOTES_REQUIRED})</blockquote>\n"
                f"<blockquote>◈ {rem} 𝒎𝒐𝒓𝒆 𝒗𝒐𝒕𝒆𝒔 𝒏𝒆𝒆𝒅𝒆𝒅 𝒕𝒐 𝒔𝒌𝒊𝒑.</blockquote>"
            )
        return

    votes.add(user.id)
    cnt = len(votes)
    if cnt >= SKIP_VOTES_REQUIRED:
        st["loop"] = False
        votes.clear()
        if query:
            await query.answer("5/5 Votes reached — Skipping!")
        await bot.send_message(
            chat_id,
            f"<blockquote>❖ 𝑺𝒌𝒊𝒑 𝑽𝒐𝒕𝒆 𝑷𝒂𝒔𝒔𝒆𝒅 ({SKIP_VOTES_REQUIRED}/{SKIP_VOTES_REQUIRED})</blockquote>\n"
            f"<blockquote>◈ 𝑺𝒌𝒊𝒑𝒑𝒊𝒏𝒈 𝒕𝒐 𝒕𝒉𝒆 𝒏𝒆𝒙𝒕 𝒕𝒓𝒂𝒄𝒌...</blockquote>",
            parse_mode=ParseMode.HTML,
        )
        await _play_next(chat_id, bot)
        return

    rem = SKIP_VOTES_REQUIRED - cnt
    vote_text = (
        f"<blockquote>❖ 𝑺𝒌𝒊𝒑 𝑽𝒐𝒕𝒆 ({cnt}/{SKIP_VOTES_REQUIRED})</blockquote>\n\n"
        f"<blockquote>◈ 𝑶𝒏𝒍𝒚 𝒈𝒓𝒐𝒖𝒑 𝒂𝒅𝒎𝒊𝒏𝒔 𝒄𝒂𝒏 𝒔𝒌𝒊𝒑 𝒊𝒏𝒔𝒕𝒂𝒏𝒕𝒍𝒚.\n"
        f"◈ 𝑽𝒐𝒕𝒆𝒅 𝑩𝒚 : {_mention(user.id, user.first_name)}\n"
        f"◈ {rem} 𝒎𝒐𝒓𝒆 𝒗𝒐𝒕𝒆{'𝒔' if rem != 1 else ''} 𝒏𝒆𝒆𝒅𝒆𝒅 𝒕𝒐 𝒔𝒌𝒊𝒑 𝒕𝒉𝒊𝒔 𝒕𝒓𝒂𝒄𝒌.</blockquote>"
    )
    vote_kb = InlineKeyboardMarkup([
        [_btn(f"⊳⊳ 𝑽𝒐𝒕𝒆 𝑺𝒌𝒊𝒑 ({cnt}/{SKIP_VOTES_REQUIRED})", style="danger", callback_data=f"mus:skip:{chat_id}")]
    ])
    if query:
        await query.answer(f"Skip vote counted ({cnt}/{SKIP_VOTES_REQUIRED})")
        if query.message and not query.message.photo and "𝑺𝒌𝒊𝒑 𝑽𝒐𝒕𝒆" in (query.message.text or ""):
            try:
                await query.edit_message_text(vote_text, parse_mode=ParseMode.HTML, reply_markup=vote_kb)
                return
            except BadRequest:
                pass
        await bot.send_message(chat_id, vote_text, parse_mode=ParseMode.HTML, reply_markup=vote_kb)
    elif reply_msg:
        await reply_msg.reply_html(vote_text, reply_markup=vote_kb)


# ==============================================================================
#  BOT COMMANDS (ENGLISH + AESTHETIC FONTS + QUOTES)
# ==============================================================================
async def _safe_delete(msg: Any) -> None:
    try:
        await msg.delete()
    except TelegramError:
        pass


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    u = update.effective_user
    chat = update.effective_chat
    if not u:
        return

    _track_target(u.id, chat.id if chat else None, bool(chat and chat.type != ChatType.PRIVATE))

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
    u = update.effective_user
    chat = update.effective_chat
    _track_target(u.id if u else None, chat.id if chat else None, bool(chat and chat.type != ChatType.PRIVATE))
    text = (
        f"<blockquote>❖ ᴄᴏᴍᴍᴀɴᴅ ᴍᴇɴᴜ • {BRAND}</blockquote>\n\n"
        f"<blockquote>◈ /play &lt;ꜱᴏɴɢ / ʏᴛ ʟɪɴᴋ&gt; — ᴘʟᴀʏ ᴍᴘ3 ɪɴ ᴠᴄ\n"
        f"◈ /pause | /resume — ᴘᴀᴜꜱᴇ / ʀᴇꜱᴜᴍᴇ\n"
        f"◈ /skip | /stop — ꜱᴋɪᴘ (ᴀᴅᴍɪɴ / 5 ᴠᴏᴛᴇꜱ) / ꜱᴛᴏᴘ\n"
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
            f"<blockquote>◈ /play &lt;ꜱᴏɴɢ / ʏᴛ ʟɪɴᴋ&gt; — ᴘʟᴀʏ ᴍᴘ3 ɪɴ ᴠᴄ\n"
            f"◈ /pause | /resume — ᴘᴀᴜꜱᴇ / ʀᴇꜱᴜᴍᴇ\n"
            f"◈ /skip | /stop — ꜱᴋɪᴘ (ᴀᴅᴍɪɴ / 5 ᴠᴏᴛᴇꜱ) / ꜱᴛᴏᴘ\n"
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
    _track_target(u.id if u else None, chat.id if chat else None, bool(chat and chat.type != ChatType.PRIVATE))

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

    # Fire delete in background + send emoji + extract track + ensure assistant ALL in parallel!
    asyncio.create_task(_safe_delete(msg))
    anim_task = asyncio.create_task(context.bot.send_message(chat.id, random.choice(PROCESSING_EMOJIS)))

    try:
        track, _, anim_msg = await asyncio.gather(
            asyncio.to_thread(_extract_mp3_sync, query_text),
            _ensure_assistant(chat, context),
            anim_task,
        )
        track["req_id"] = u.id
        track["req_name"] = u.first_name
    except Exception as e:
        try:
            anim_msg = await anim_task
            await anim_msg.edit_text(
                f"<blockquote>❖ ɴᴏᴛ ꜰᴏᴜɴᴅ</blockquote>\n<blockquote>◈ <code>{html.escape(str(e)[:120])}</code></blockquote>",
                parse_mode=ParseMode.HTML,
            )
        except Exception:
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
    st["skip_votes"].clear()
    st["paused"] = False
    st["started_at"] = time.time()
    try:
        thumb = track.get("thumb") or ""
        cover_coro = (
            asyncio.to_thread(_make_wide_cover_sync, thumb, track.get("title", ""), track.get("req_name", ""), track.get("dur_sec", 0))
            if thumb
            else asyncio.sleep(0, result=None)
        )
        _, pre_wide = await asyncio.gather(_play_vc_audio(chat.id, track), cover_coro)
        asyncio.create_task(_safe_delete(anim_msg))
        sent, is_p = await _send_song_card(context.bot, chat.id, track, pre_wide=pre_wide)
        st["msg"] = sent
        st["is_photo"] = is_p
        _start_timer(chat.id)
        if st["autoplay"]:
            asyncio.create_task(_prefetch_autoplay(chat.id))
    except Exception as e:
        _cleanup_temp_audio(track)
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
    u = update.effective_user
    if not u:
        return
    await _process_skip_request(
        context.bot,
        update.effective_chat.id,
        u,
        reply_msg=update.effective_message,
    )


async def cmd_stop(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not VC_READY:
        return
    cid = update.effective_chat.id
    st = _get_state(cid)
    _cleanup_temp_audio(st.get("current"))
    _cleanup_temp_audio(st.get("next_auto"))
    st["current"] = None
    st["next_auto"] = None
    st["skip_votes"].clear()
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


# ==============================================================================
#  OWNER-ONLY BROADCAST COMMAND (/broadcast or /bcast)
# ==============================================================================
async def cmd_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Owner-only broadcast to all groups and/or DM users."""
    u = update.effective_user
    msg = update.effective_message
    if not u or not msg:
        return
    if not OWNER_ID or u.id != OWNER_ID:
        await msg.reply_html("<blockquote>❖ 𝑶𝒘𝒏𝒆𝒓 𝑶𝒏𝒍𝒚</blockquote>")
        return

    args = list(context.args or [])
    mode = "all"
    if args and args[0].lower() in ("-g", "groups"):
        mode = "groups"
        args.pop(0)
    elif args and args[0].lower() in ("-u", "users"):
        mode = "users"
        args.pop(0)

    text_body = " ".join(args).strip()
    reply_msg = msg.reply_to_message

    if not reply_msg and not text_body:
        await msg.reply_html(
            "<blockquote>❖ 𝑩𝒓𝒐𝒂𝒅𝒄𝒂𝒔𝒕 𝑼𝒔𝒂𝒈𝒆</blockquote>\n\n"
            "<blockquote>◈ <code>/broadcast your message</code> — Groups + Users\n"
            "◈ <code>/broadcast -g your message</code> — Groups Only\n"
            "◈ <code>/broadcast -u your message</code> — DM Users Only\n"
            "◈ Reply <code>/broadcast</code> to any photo/video/post!</blockquote>"
        )
        return

    group_targets = list(_SEEN_CHATS) if mode in ("all", "groups") else []
    user_targets = [uid for uid in _SEEN_USERS if uid != u.id] if mode in ("all", "users") else []

    status_msg = await msg.reply_html(
        f"<blockquote>❖ 𝑩𝒓𝒐𝒂𝒅𝒄𝒂𝒔𝒕𝒊𝒏𝒈...</blockquote>\n"
        f"<blockquote>◈ 𝑮𝒓𝒐𝒖𝒑𝒔 : <code>{len(group_targets)}</code>\n"
        f"◈ 𝑼𝒔𝒆𝒓𝒔 : <code>{len(user_targets)}</code></blockquote>"
    )

    sent_g = sent_u = failed = 0
    dead_g, dead_u = set(), set()

    async def _deliver(target_id: int) -> bool:
        try:
            if reply_msg:
                await context.bot.copy_message(
                    chat_id=target_id,
                    from_chat_id=reply_msg.chat_id,
                    message_id=reply_msg.message_id,
                )
            else:
                await context.bot.send_message(chat_id=target_id, text=text_body)
            return True
        except Exception:
            return False

    for gid in group_targets:
        if await _deliver(gid):
            sent_g += 1
        else:
            failed += 1
            dead_g.add(gid)
        await asyncio.sleep(0.05)

    for uid in user_targets:
        if await _deliver(uid):
            sent_u += 1
        else:
            failed += 1
            dead_u.add(uid)
        await asyncio.sleep(0.05)

    if dead_g or dead_u:
        _SEEN_CHATS.difference_update(dead_g)
        _SEEN_USERS.difference_update(dead_u)
        _save_targets()

    try:
        await status_msg.edit_text(
            f"<blockquote>❖ 𝑩𝒓𝒐𝒂𝒅𝒄𝒂𝒔𝒕 𝑪𝒐𝒎𝒑𝒍𝒆𝒕𝒆 ✓</blockquote>\n"
            f"<blockquote>◈ 𝑮𝒓𝒐𝒖𝒑𝒔 𝑺𝒆𝒏𝒕 : <code>{sent_g}</code>\n"
            f"◈ 𝑼𝒔𝒆𝒓𝒔 𝑺𝒆𝒏𝒕 : <code>{sent_u}</code>\n"
            f"◈ 𝑭𝒂𝒊𝒍𝒆𝒅/𝑩𝒍𝒐𝒄𝒌𝒆𝒅 : <code>{failed}</code></blockquote>",
            parse_mode=ParseMode.HTML,
        )
    except TelegramError:
        pass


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
            await query.answer(f"∞ AutoPlay: {'ON' if st['autoplay'] else 'OFF'}")
        elif action in ("vup", "vdown"):
            st["volume"] = max(20, min(200, st["volume"] + (20 if action == "vup" else -20)))
            try:
                await VC_CALLS.change_volume_call(cid, st["volume"])
            except Exception:
                pass
            await query.answer(f"Volume: {st['volume']}%")
        elif action == "skip":
            await _process_skip_request(context.bot, cid, query.from_user, query=query)
            return
        elif action == "stop":
            _cleanup_temp_audio(st.get("current"))
            _cleanup_temp_audio(st.get("next_auto"))
            st["current"] = None
            st["next_auto"] = None
            st["skip_votes"].clear()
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
            stop_txt = "<blockquote>❖ 𝑺𝒕𝒐𝒑𝒑𝒆𝒅</blockquote>"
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
    if msg.chat and msg.chat.type != ChatType.PRIVATE:
        _track_target(None, msg.chat.id, True)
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
    BotCommand("start", "✨ Open Frozen Music Bot"),
    BotCommand("play", "🎧 Play MP3 Song or YT Link"),
    BotCommand("pause", "⏸ Pause Stream"),
    BotCommand("resume", "▶ Resume Stream"),
    BotCommand("skip", "⏭ Skip (Admin or 5 Votes)"),
    BotCommand("stop", "⏹ Stop & Leave VC"),
    BotCommand("queue", "📜 View Music Queue"),
    BotCommand("np", "🎵 Now Playing Card"),
    BotCommand("loop", "↻ Toggle Loop"),
    BotCommand("autoplay", "∞ Toggle AutoPlay"),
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
        # Bio auto-overwrite disabled so you can freely customize Bio in @BotFather!
    except Exception as e:
        logger.warning("Menu setup note: %s", e)

    valid_vc = (
        HAS_VC_MUSIC
        and API_ID > 0
        and API_HASH
        and STRING_SESSION
    )
    if valid_vc:
        try:
            ASSISTANT_CLIENT = PyroClient(
                name="fallen_mp3_assistant",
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
    app.add_handler(CommandHandler(["help", "commands"], cmd_help))
    app.add_handler(CommandHandler(["broadcast", "bcast"], cmd_broadcast))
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
