#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════╗
║             ᴡɪᴢᴀʀᴅ ᴍᴇɢᴀ ʙᴏᴛ — ᴀʟʟ-ɪɴ-ᴏɴᴇ ᴛᴇʟᴇɢʀᴀᴍ ʙᴏᴛ        ║
║                         ʙʏ- ᴡɪᴢᴀʀᴅ                           ║
╚══════════════════════════════════════════════════════════════╝

Plug & Play Single-File Bot (Python 3.9+ | Fully Async | Built-in SQLite WAL)
Sirf BOT_TOKEN daalo aur run karo — koi extra API key ya MongoDB nahi chahiye!

Install Command (Full — Including Fastest VC Music/Video Bot):
    pip install "python-telegram-bot>=20.7" pyrogram==2.0.106 tgcrypto py-tgcalls==0.9.7 yt-dlp pillow pypdf gTTS qrcode deep-translator
    (Note: VPS par ffmpeg bhi installed hona chahiye: sudo apt install ffmpeg -y)

Minimal Install (Core + Games + Moderation + Economy without VC Music):
    pip install "python-telegram-bot>=20.7"

Run:
    python3 wizard_mega_bot.py
"""

from __future__ import annotations

import ast
import asyncio
import datetime
import html
import io
import json
import logging
import math
import operator
import os
import random
import re
import secrets
import sqlite3
import string
import time
import urllib.parse
import urllib.request
from collections import defaultdict, deque
from typing import Any, Dict, List, Optional, Set, Tuple

from telegram import (
    BotCommand,
    ChatMember,
    ChatPermissions,
    MenuButtonCommands,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQueryResultArticle,
    InputTextMessageContent,
    Update,
)
from telegram.constants import ChatMemberStatus, ChatType, ParseMode
from telegram.error import BadRequest, Forbidden, TelegramError
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CallbackQueryHandler,
    ChatMemberHandler,
    CommandHandler,
    ContextTypes,
    InlineQueryHandler,
    MessageHandler,
    filters,
)

# ==============================================================================
#  CONFIGURATION — YAHAN APNE DETAILS FILL KARO!
# ==============================================================================
# 1) Main Bot Token (@BotFather se milega) — REQUIRED
BOT_TOKEN: str = os.getenv("BOT_TOKEN", "9203838510:AAEuis0rPL_cXKKKBmVS3K_f6uPT8ZcnGto").strip()

# 2) Apna Telegram Numeric ID (@userinfobot se milega) — OPTIONAL (/broadcast, /stats)
OWNER_ID: int = int((os.getenv("OWNER_ID", "8712938014") or "8712938014").strip())

# 3) VC Music/Video Bot ke liye (Dusri Assistant ID jo VC join karegi):
#    API_ID & API_HASH -> https://my.telegram.org se milenge
#    STRING_SESSION    -> Pyrogram v2 String Session (apni dusri ID ka)
API_ID: int = int((os.getenv("API_ID", "36734674") or "36734674").strip())
API_HASH: str = os.getenv("API_HASH", "818df1a4215ea58c4f9ffd91329348d2").strip()
STRING_SESSION: str = os.getenv("STRING_SESSION", "BQCZzqEAdJBRNxRAGnIFQsohmv_OcGZDgkxB9kVATnxY-yrK_e3VpHw_wve88UabzGyGg783rqxu6mXDqJIEQBPrEaXBuJhyBMBu0-w6E6-P2XJYwa68rmTvID4OxlB7_m_Lls35-hi1IIA_J76-p9r7B5b6UnJDEi-JMM-HzB0iXB8kKCjxFnanuwRroplPCaDHkZOzNejWzuCClbRZPh-nfM4XpoKgTJBPfT-bor2AvsC7AXnqijJ5dpA5TUM2o7Wx0chgbPL69PYxhWMgnJ1AJjVEa-l6KfBJr5hGnB4HmHA9VEwsG-Pb5yTAAk1Z16DZbK9r3GkNcbznOgeeYHFvjsbSPQAAAAIk0VMcAA").strip()
YT_COOKIES: str = os.getenv("YT_COOKIES", "").strip()  # Optional: Netscape cookies.txt content for YouTube

DB_PATH: str = "wizard_mega_bot.db"

BRAND: str = "ʙʏ- ᴡɪᴢᴀʀᴅ"
LINE: str = "━━━━━━━━━━━━━━━━━━━━"

# ==============================================================================
#  OPTIONAL DEPENDENCIES (GRACEFUL FALLBACKS — BOT NEVER CRASHES)
# ==============================================================================
try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    from pypdf import PdfWriter
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False

try:
    from gtts import gTTS
    HAS_GTTS = True
except ImportError:
    HAS_GTTS = False

try:
    import qrcode
    HAS_QRCODE = True
except ImportError:
    HAS_QRCODE = False

try:
    from deep_translator import GoogleTranslator
    HAS_TRANSLATOR = True
except ImportError:
    HAS_TRANSLATOR = False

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
    from pyrogram.errors import UserAlreadyParticipant, InviteHashExpired
    import pyrogram.errors as _pyro_errs
    if not hasattr(_pyro_errs, "GroupcallForbidden"):
        class GroupcallForbidden(Exception):
            pass
        _pyro_errs.GroupcallForbidden = GroupcallForbidden
    from pytgcalls import PyTgCalls
    try:
        # PyTgCalls v2.x
        from pytgcalls.types import MediaStream, AudioQuality, VideoQuality
        PYTGCALLS_V2 = True
        HAS_VC_MUSIC = True
    except ImportError:
        # PyTgCalls v0.9.7 (Classic & Ultra-Fast on Python 3.9)
        from pytgcalls.types.input_stream import AudioPiped, AudioVideoPiped
        from pytgcalls.types.input_stream.quality import HighQualityAudio, MediumQualityVideo
        PYTGCALLS_V2 = False
        HAS_VC_MUSIC = True
except Exception as _vc_imp_err:
    HAS_VC_MUSIC = False
    VC_IMPORT_ERROR = f"{type(_vc_imp_err).__name__}: {_vc_imp_err}"

# ==============================================================================
#  LOGGING
# ==============================================================================
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger("WizardMegaBot")

# ==============================================================================
#  50 UNIQUE TRUTHS & 50 UNIQUE DARES (HINGLISH / ENGLISH FUN MIX)
# ==============================================================================
TRUTHS: List[str] = [
    "Apna sabse bada secret batao jo is group mein kisi ko nahi pata!",
    "Is group mein sabse pehle kisko dekh kar tumhe laga tha 'ye bada mast banda/bandi hai'?",
    "Last time tumne Google par sabse ajeeb cheez kya search ki thi?",
    "Apne phone ki gallery mein sabse embarrassing photo kaunsi hai? Describe karo!",
    "Kabhi kisi ka message dekh kar jaan-bujh kar 3 din tak ignore kiya hai? Kisko?",
    "Agar tumhe 24 ghante ke liye invisible hone ki power mile, toh sabse pehla kaam kya karoge?",
    "Apna sabse pehla crush kaun tha aur kya unhe kabhi pata chala?",
    "Koi aisi jhooth jo tumne apne parents se bola aur aaj tak pakde nahi gaye?",
    "Is group mein sabse zyada nautanki / drama kaun karta hai? Naam lo!",
    "Exam mein cheating karne ka sabse khatarnak tareeka jo tumne kabhi try kiya ho?",
    "Agar tumhe is group ke kisi ek member ke sath ek island par fasna pade, toh kisko chunoge?",
    "Last time tum kab aur kyun roye the?",
    "Apni sabse buri aadat batao jise tum chhodna chahte ho par chhod nahi pa rahe.",
    "Kya tumne kabhi kisi aur ke phone ka chat chupke se padha hai?",
    "Tumhari life ka sabse embarrassing public moment kaunsa tha?",
    "Agar tumhe ₹10 Lakh milen par condition ye ho ki 1 saal phone nahi chala sakte, loge?",
    "Is group mein sabse zyada smart aur sabse zyada lazy kaun lagta hai?",
    "Kabhi kisi ko galti se 'I love you' ya galat chat send kar diya hai?",
    "Tumhara sabse bada dar (fear) kya hai jo sunne mein funny lagta hai?",
    "Koi aisa gaana jo tum akele mein full volume par gaate ho par sabke samne nahi maanoge?",
    "Apne best friend ki koi ek aisi baat batao jo tumhe irritate karti hai.",
    "Kya tumne kabhi fake sick hone ka natak karke school/college/kaam skip kiya hai?",
    "Sabse mehangi cheez jo tumne kabhi tod di aur ilzaam kisi aur par daal diya?",
    "Agar tumhare ex ya crush abhi tumhe 'Hi' bheje, toh tumhara exact reply kya hoga?",
    "Is group mein kiska sense of humor tumhe sabse best lagta hai?",
    "Apne screen time ka sach batao — roz kitne ghante phone chalate ho?",
    "Kabhi kisi ke birthday par bina gift ke gaye ho ya kisi ka gift aage pass kiya hai?",
    "Agar tumhe apna naam badalna pade, toh kya naya naam rakhoge?",
    "Kya tumne kabhi kisi teacher ya boss ko galti se 'Mummy/Papa' bola hai?",
    "Tumhari sabse badi guilty pleasure food kya hai jo raat ko 2 baje khate ho?",
    "Is group mein kisko tum apna sabse bada secret trust karke bata sakte ho?",
    "Kabhi kisi ke samne cool banne ke chakkar mein khud ki beizzati karwayi hai?",
    "Agar tumhe apni life ka ek din dobara jeene ka mauka mile, kaunsa din chunoge?",
    "Apne Instagram/Telegram par sabse zyada kisko stalk karte ho?",
    "Kya tumne kabhi kisi dost ka khana chupke se kha kar kaha 'mujhe nahi pata kisne khaya'?",
    "Sabse ajeeb sapna (dream) jo tumhe aaj bhi yaad hai?",
    "Agar tumhe 1 crore mile par tumhe apna best friend chhodna pade, kya karoge?",
    "Is group mein sabse pehle kiski shaadi hone ke chances lagte hain?",
    "Kabhi kisi se udhaar lekar wapas dena bhool gaye (ya jaan-bujh kar nahi diya)?",
    "Apni sabse badi talent batao jo abhi tak duniya se chhupi hui hai.",
    "Kya tumne kabhi kisi ke status/story ko dekhne ke liye fake account banaya hai?",
    "Agar tum aaj Prime Minister ban jao, toh sabse pehla rule kya banaoge?",
    "Tumne last time kisi ko dil se sorry kab bola tha?",
    "Is group mein kaun sabse zyada late reply karta hai?",
    "Apne childhood ki sabse funny memory batao jise yaad karke aaj bhi hasi aati hai.",
    "Kya tumne kabhi kisi movie ya anime ke liye sach mein aansu bahaye hain? Kaunsi?",
    "Agar tumhara phone bina lock ke is group ke kisi member ko 5 minute ke liye mil jaye, sabse pehle kya delete karoge?",
    "Tumhari sabse badi wish kya hai jo is saal puri karni hai?",
    "Kisi aise insaan ka naam batao jisse tum firse baat start karna chahte ho.",
    "Agar is group ka ek movie title rakhna ho, toh kya naam rakhoge aur villain kaun hoga?",
]

DARES: List[str] = [
    "Agle 5 minutes tak har message mein sirf emojis use karo — ek bhi word nahi!",
    "Is group mein apni sabse funny selfie ya random funny sticker abhi bhejo!",
    "Ek 10-second ka voice note bhejo jisme tum koi filmi dialogue full drama ke sath bol rahe ho!",
    "Agle 3 messages tak har sentence ke end mein 'ji huzoor 🫡' lagana zaroori hai!",
    "Group mein kisi bhi 1 random member ki 3 lines mein royal tareef (shayarana style) likho!",
    "Apne Telegram bio ko agle 10 minutes ke liye 'Certified Nautanki 🤡' ya 'Wizard Fan 👑' set karo!",
    "Bina dekhe keyboard par apna pura naam type karke abhi group mein bhejo!",
    "Ek voice note mein apna favourite gaana 10 seconds tak gaa kar sunao (besura bhi chalega)!",
    "Group ke sabse last active member ko tag karke likho: 'Tum mere asli hero ho, autograph do!'",
    "Agle 5 minutes tak sirf SHUDH HINDI mein baat karo (ek bhi English word nahi)!",
    "Apne phone ki battery percentage aur last 3 emojis jo tumne use kiye, abhi bhejo!",
    "Ek 4-line ki funny rap ya shayari likho is group ke upar — 1 minute ke andar!",
    "Group mein announce karo: 'Main aaj se chai aur samosa party de raha hoon, sab list banao!'",
    "Kisi ek member ko tag karke unhe ek naya funny nickname do aur reason batao!",
    "Agle 4 messages ulta (reverse spelling mein) likh kar bhejo!",
    "Apne camera se aas-paas ki kisi bhi random cheez ki photo bhejo aur uski ₹1 Crore mein neelami (auction) karo!",
    "Ek voice note mein 5 seconds tak lagatar villain wali hasi (Muahahaha!) haso!",
    "Group mein likho 'Mujhe bhook lagi hai' aur uske baad 5 different khane ke emojis bhejo!",
    "Kisi ek admin ko tag karke unhe ek funny award do (jaise 'Best Late-Reply Award 🏆')!",
    "Agle 3 minutes tak har message ALL CAPS mein likho jaise tum chilla rahe ho!",
    "Apne sabse recent saved sticker ko bhejo aur us par ek tragic story likho!",
    "Group mein ek original joke sunao — agar kisi ne nahi hasa toh ek aur dare milega!",
    "Ek voice note mein tongue-twister 'Kacha papad pakka papad' 5 baar fast bol kar bhejo!",
    "Is group ke 3 members ko Bollywood characters assign karo aur reason batao!",
    "Apna favourite cartoon character ka naam likho aur uski tarah 2 lines baat karo!",
    "Agle 5 minutes tak har reply mein kam se kam 2 rhymes (tukbandi) honi chahiye!",
    "Group mein sabko ek motivational speech do — sirf 3 lines mein, full Sandeep Maheshwari style!",
    "Apne naam ke har letter se ek funny adjective likh kar bhejo!",
    "Group mein apna sabse weird food combination batao aur defend karo ki wo tasty hai!",
    "Ek voice note mein radio RJ ban kar is group ka live weather report sunao!",
    "Kisi bhi member ko tag karke unse pucho: 'Kya aap mere sath chai peene chalenge?'",
    "Agle 3 messages mein koi bhi vowel 'a' use mat karo!",
    "Group mein 10 seconds ke andar 10 different fruits ke naam ek hi message mein likho!",
    "Apne sabse funny meme ya GIF ko abhi group mein drop karo!",
    "Ek fictional news breaking headline likho jisme is group ke 2 members ka naam ho!",
    "Agle 5 minutes tak har message ke shuru mein 'Breaking News 🚨:' lagao!",
    "Group mein kisi ek member ke liye ek cute/funny matrimonial bio likho!",
    "Ek voice note mein 1 se 20 tak ulta (20 se 1) bina ruke count karo!",
    "Apne last copy-pasted text (agar safe ho) ko group mein share karo!",
    "Group mein declare karo ki aaj se tum is group ke 'Official Chaiwala' ho aur menu likho!",
    "Kisi ek member ko tag karo aur unhe 10 mein se 'Vibe Rating' do ek funny reason ke sath!",
    "Agle 4 messages sirf 2-2 words ke hi hone chahiye!",
    "Group mein apna dream superhero naam aur sabse bekaar superpower invent karke batao!",
    "Ek voice note mein kisi celebrity ya cartoon ki awaaz copy karne ki koshish karo!",
    "Group ke owner/admin ki tareef mein ek dramatic 2-line shayari likho!",
    "Apne favorite food ka naam bina uska naam liye 3 clues mein describe karo, sab guess karenge!",
    "Agle 3 minutes tak har baat ke baad 'Samjhe kya? 😎' likho!",
    "Group mein sabse zyada bolne wale member ko tag karke bolo: 'Thoda saans le lo bhai/behen!'",
    "Ek mini horror story likho sirf 2 sentences mein aur group mein bhejo!",
    "Bot ko tag karke likho 'ᴡɪᴢᴀʀᴅ ʙᴏᴛ ɪs ᴛʜᴇ ɢᴏᴀᴛ 🐐' aur group mein ek poll idea suggest karo!",
]

ROASTS: List[str] = [
    "{name}, tumhara dimag Wi-Fi ki tarah hai — signal full dikhta hai par internet chalta hi nahi! 📶",
    "{name}, tum itne slow ho ki Internet Explorer bhi tumhe dekh kar 'bhai fast chal' bol de! 🐢",
    "{name}, tumhara confidence dekh kar lagta hai tum bina padhe exam mein topper banne ka sapna dekhte ho! 📚",
    "{name}, tumhari baatein 404 Error jaisi hain — matlab dhoondhne par bhi sense nahi milta! 💻",
    "{name}, tum itne lazy ho ki agar neend ka Olympic hota toh tum gold medal lene bhi nahi jaate! 🛌",
    "{name}, tumhara sense of humor Windows Vista jaisa hai — kabhi kabhi hang ho jata hai! 🪟",
    "{name}, tumhe dekh kar lagta hai bhagwan ne smartness baantte time tumhe 'Skip Ad' kar diya! ⏭️",
    "{name}, tumhari battery aur tumhari patience dono 1% par hi chalti hain! 🪫",
    "{name}, tum group mein aise aate ho jaise bina bulaye shaadi mein paneer khane aaye ho! 🍛",
    "{name}, tumhara logic aur maths ke tough questions dono samajh ke bahar hain! 🤯",
    "{name}, tum itne dramatic ho ki Ekta Kapoor tumhe dekh kar naya serial launch kar de! 📺",
    "{name}, tumhari typing speed dekh kar keyboard bhi thak kar so jata hai! ⌨️",
]

COMPLIMENTS: List[str] = [
    "{name}, tumhari vibe itni mast hai ki pura group bright ho jata hai! ✨",
    "{name}, sach mein tumhara sense of humor top-notch hai — legend material! 👑",
    "{name}, tumhare jaise genuine log aajkal rare milte hain, keep shining! 🌟",
    "{name}, jab tum group mein aate ho toh chat mein jaan aa jati hai! 🔥",
    "{name}, tumhari creativity aur energy dono next level hain! ⚡",
    "{name}, duniya ko tumhare jaise aur positive logon ki zaroorat hai! 💫",
    "{name}, tumhara style aur confidence dono 10/10 hain! 🎯",
    "{name}, tum ekdum solid insaan ho — har kisi ka din bana dete ho! 💎",
    "{name}, tumhari smile aur positivity dono contagious hain! 😊",
    "{name}, tum bina koshish kiye bhi sabse cool lagte ho! 😎",
]

BAD_WORDS: Set[str] = {
    "bc", "mc", "bhenchod", "madarchod", "chutiya", "gandu", "harami",
    "fuck", "fucking", "bitch", "asshole", "bastard", "slut",
}

SHOP_ITEMS: Dict[str, Tuple[str, int]] = {
    "wizard_king": ("👑 ᴡɪᴢᴀʀᴅ ᴋɪɴɢ", 1500),
    "legend": ("🔥 ʟᴇɢᴇɴᴅ", 1000),
    "shadow": ("🥷 sʜᴀᴅᴏᴡ ɴɪɴᴊᴀ", 800),
    "vip": ("💎 ᴠɪᴘ ᴍᴇᴍʙᴇʀ", 600),
    "thunder": ("⚡ ᴛʜᴜɴᴅᴇʀ ʟᴏʀᴅ", 1200),
    "chai_lover": ("☕ ᴄʜᴀɪ ʙᴏss", 400),
}

# ==============================================================================
#  DATABASE LAYER (SQLITE WAL — ULTRA FAST & ZERO SETUP)
# ==============================================================================
class Database:
    def __init__(self, path: str) -> None:
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self.conn.execute("PRAGMA synchronous=NORMAL;")
        self._init_tables()

    def _init_tables(self) -> None:
        cur = self.conn.cursor()
        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT DEFAULT '',
                first_name TEXT DEFAULT 'User',
                xp INTEGER DEFAULT 0,
                level INTEGER DEFAULT 1,
                coins INTEGER DEFAULT 250,
                daily_ts REAL DEFAULT 0,
                work_ts REAL DEFAULT 0,
                rob_ts REAL DEFAULT 0,
                title TEXT DEFAULT '✨ ᴍᴇᴍʙᴇʀ',
                afk_reason TEXT DEFAULT '',
                afk_since REAL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS groups (
                chat_id INTEGER PRIMARY KEY,
                title TEXT DEFAULT '',
                welcome_on INTEGER DEFAULT 1,
                goodbye_on INTEGER DEFAULT 0,
                antilink_on INTEGER DEFAULT 0,
                antispam_on INTEGER DEFAULT 1,
                badwords_on INTEGER DEFAULT 0,
                nightmode_on INTEGER DEFAULT 0,
                rules TEXT DEFAULT '1. Respect everyone.\n2. No spam or self-promotion.\n3. Enjoy & have fun!',
                confess_on INTEGER DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS warns (
                chat_id INTEGER,
                user_id INTEGER,
                count INTEGER DEFAULT 0,
                PRIMARY KEY (chat_id, user_id)
            );

            CREATE TABLE IF NOT EXISTS filters (
                chat_id INTEGER,
                trigger TEXT,
                reply TEXT,
                PRIMARY KEY (chat_id, trigger)
            );

            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                task TEXT,
                done INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS notes (
                user_id INTEGER,
                name TEXT,
                content TEXT,
                PRIMARY KEY (user_id, name)
            );

            CREATE TABLE IF NOT EXISTS group_members (
                chat_id INTEGER,
                user_id INTEGER,
                first_name TEXT,
                username TEXT,
                last_seen REAL,
                PRIMARY KEY (chat_id, user_id)
            );

            CREATE TABLE IF NOT EXISTS confessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                target_chat_id INTEGER,
                sender_id INTEGER,
                text TEXT,
                status TEXT DEFAULT 'pending'
            );
            """
        )
        self.conn.commit()

    def ensure_user(self, user_id: int, first_name: str = "User", username: str = "") -> sqlite3.Row:
        self.conn.execute(
            """
            INSERT INTO users (user_id, first_name, username)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                first_name = excluded.first_name,
                username = excluded.username
            """,
            (user_id, first_name or "User", username or ""),
        )
        self.conn.commit()
        return self.conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()

    def get_user(self, user_id: int) -> Optional[sqlite3.Row]:
        return self.conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()

    def add_coins(self, user_id: int, delta: int) -> int:
        self.ensure_user(user_id)
        self.conn.execute(
            "UPDATE users SET coins = MAX(0, coins + ?) WHERE user_id = ?",
            (delta, user_id),
        )
        self.conn.commit()
        row = self.get_user(user_id)
        return row["coins"] if row else 0

    def add_xp(self, user_id: int, xp_gain: int, coin_gain: int = 0) -> Tuple[bool, int]:
        row = self.ensure_user(user_id)
        new_xp = row["xp"] + xp_gain
        old_lvl = row["level"]
        new_lvl = max(1, int(math.sqrt(new_xp / 50)) + 1)
        self.conn.execute(
            "UPDATE users SET xp = ?, level = ?, coins = coins + ? WHERE user_id = ?",
            (new_xp, new_lvl, coin_gain, user_id),
        )
        self.conn.commit()
        return (new_lvl > old_lvl), new_lvl

    def ensure_group(self, chat_id: int, title: str = "") -> sqlite3.Row:
        self.conn.execute(
            """
            INSERT INTO groups (chat_id, title)
            VALUES (?, ?)
            ON CONFLICT(chat_id) DO UPDATE SET
                title = CASE WHEN excluded.title != '' THEN excluded.title ELSE groups.title END
            """,
            (chat_id, title or ""),
        )
        self.conn.commit()
        return self.conn.execute("SELECT * FROM groups WHERE chat_id = ?", (chat_id,)).fetchone()

    def toggle_group_setting(self, chat_id: int, col: str) -> int:
        allowed = {"welcome_on", "goodbye_on", "antilink_on", "antispam_on", "badwords_on", "nightmode_on", "confess_on"}
        if col not in allowed:
            return 0
        row = self.ensure_group(chat_id)
        new_val = 0 if row[col] else 1
        self.conn.execute(f"UPDATE groups SET {col} = ? WHERE chat_id = ?", (new_val, chat_id))
        self.conn.commit()
        return new_val

    def touch_member(self, chat_id: int, user_id: int, first_name: str, username: str) -> None:
        self.conn.execute(
            """
            INSERT INTO group_members (chat_id, user_id, first_name, username, last_seen)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(chat_id, user_id) DO UPDATE SET
                first_name = excluded.first_name,
                username = excluded.username,
                last_seen = excluded.last_seen
            """,
            (chat_id, user_id, first_name or "User", username or "", time.time()),
        )
        self.conn.commit()


db = Database(DB_PATH)

# ==============================================================================
#  IN-MEMORY RUNTIME STATE (FAST GAMES, TIMERS, ANTI-SPAM, SESSIONS)
# ==============================================================================
XP_COOLDOWN: Dict[int, float] = {}
SPAM_TRACKER: Dict[Tuple[int, int], deque] = defaultdict(lambda: deque(maxlen=8))

# Truth/Dare non-repeating shuffled decks per chat
TD_TRUTH_DECK: Dict[int, List[int]] = {}
TD_DARE_DECK: Dict[int, List[int]] = {}

# Chor-Police active games per chat_id
CHOR_POLICE_GAMES: Dict[int, Dict[str, Any]] = {}

# Tic-Tac-Toe games per message key
TTT_GAMES: Dict[str, Dict[str, Any]] = {}

# Word Chain games per chat_id
WORDCHAIN_GAMES: Dict[int, Dict[str, Any]] = {}

# Giveaways per id
GIVEAWAYS: Dict[str, Dict[str, Any]] = {}

# Whispers per id
WHISPERS: Dict[str, Dict[str, Any]] = {}

# img2pdf & mergepdf upload buffers per user_id
IMG2PDF_BUFFER: Dict[int, List[bytes]] = {}
MERGEPDF_BUFFER: Dict[int, List[bytes]] = {}

# ==============================================================================
#  HELPERS
# ==============================================================================
def mention_html(user_id: int, name: str) -> str:
    return f'<a href="tg://user?id={user_id}">{html.escape(name or "User")}</a>'


def progress_bar(pct: int, length: int = 10) -> str:
    filled = max(0, min(length, round(pct * length / 100)))
    return "█" * filled + "░" * (length - filled)


def parse_duration(token: str) -> Optional[int]:
    """Parse '30s', '10m', '2h', '1d' into seconds."""
    m = re.fullmatch(r"(\d+)\s*([smhdSMHD])", token.strip())
    if not m:
        return None
    val = int(m.group(1))
    unit = m.group(2).lower()
    mult = {"s": 1, "m": 60, "h": 3600, "d": 86400}[unit]
    return val * mult


def format_duration(seconds: int) -> str:
    if seconds < 60:
        return f"{seconds}s"
    if seconds < 3600:
        m, s = divmod(seconds, 60)
        return f"{m}m {s}s" if s else f"{m}m"
    h, rem = divmod(seconds, 3600)
    m = rem // 60
    return f"{h}h {m}m" if m else f"{h}h"


async def is_chat_admin(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id: Optional[int] = None) -> bool:
    chat = update.effective_chat
    if not chat or chat.type == ChatType.PRIVATE:
        return True
    uid = user_id if user_id is not None else (update.effective_user.id if update.effective_user else 0)
    if OWNER_ID and uid == OWNER_ID:
        return True
    try:
        member = await context.bot.get_chat_member(chat.id, uid)
        return member.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER)
    except TelegramError:
        return False


def safe_eval_math(expr: str) -> float:
    """Safe AST-based mathematical expression evaluator."""
    allowed_ops = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }
    allowed_funcs = {
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "log": math.log10,
        "ln": math.log,
        "abs": abs,
        "round": round,
        "fact": math.factorial,
    }
    allowed_consts = {"pi": math.pi, "e": math.e}

    def _eval(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in allowed_ops:
            left, right = _eval(node.left), _eval(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 1000:
                raise ValueError("Exponent too large")
            return allowed_ops[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in allowed_ops:
            return allowed_ops[type(node.op)](_eval(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in allowed_funcs:
            args = [_eval(a) for a in node.args]
            return float(allowed_funcs[node.func.id](*args))
        if isinstance(node, ast.Name) and node.id in allowed_consts:
            return allowed_consts[node.id]
        raise ValueError("Unsupported expression")

    tree = ast.parse(expr.replace("^", "**"), mode="eval")
    return _eval(tree)


def http_get_json(url: str, timeout: int = 8) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="ignore"))


def next_td_item(chat_id: int, mode: str) -> Tuple[str, int]:
    """Return a non-repeating Truth or Dare until all 50 are cycled."""
    if mode == "truth":
        deck = TD_TRUTH_DECK.get(chat_id)
        if not deck:
            deck = list(range(len(TRUTHS)))
            random.shuffle(deck)
            TD_TRUTH_DECK[chat_id] = deck
        idx = deck.pop()
        return TRUTHS[idx], len(TRUTHS) - len(deck)
    else:
        deck = TD_DARE_DECK.get(chat_id)
        if not deck:
            deck = list(range(len(DARES)))
            random.shuffle(deck)
            TD_DARE_DECK[chat_id] = deck
        idx = deck.pop()
        return DARES[idx], len(DARES) - len(deck)


# ==============================================================================
#  START & INTERACTIVE HELP MENU (ʙʏ- ᴡɪᴢᴀʀᴅ)
# ==============================================================================
def start_keyboard(bot_username: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🎵 ᴍᴜsɪᴄ & ᴠᴄ", callback_data="help:music"),
            InlineKeyboardButton("🎮 ɢᴀᴍᴇs & ғᴜɴ", callback_data="help:games"),
        ],
        [
            InlineKeyboardButton("🛡 ᴍᴏᴅᴇʀᴀᴛɪᴏɴ", callback_data="help:mod"),
            InlineKeyboardButton("💰 ᴇᴄᴏɴᴏᴍʏ", callback_data="help:eco"),
        ],
        [
            InlineKeyboardButton("🛠 ᴜᴛɪʟɪᴛɪᴇs", callback_data="help:utils"),
            InlineKeyboardButton("🔥 ᴇɴɢᴀɢᴇᴍᴇɴᴛ", callback_data="help:engage"),
        ],
        [
            InlineKeyboardButton("➕ ᴀᴅᴅ ᴛᴏ ɢʀᴏᴜᴘ", url=f"https://t.me/{bot_username}?startgroup=true"),
        ],
    ])


HELP_PAGES: Dict[str, str] = {
    "main": (
        f"✨ <b>ᴡɪᴢᴀʀᴅ ᴍᴇɢᴀ ʙᴏᴛ</b> ✨\n"
        f"{LINE}\n"
        f"⚡ <i>ᴀʟʟ-ɪɴ-ᴏɴᴇ ɢʀᴏᴜᴘ ᴍᴀɴᴀɢᴇʀ, ɢᴀᴍᴇs, ᴇᴄᴏɴᴏᴍʏ &amp; ᴜᴛɪʟɪᴛʏ ʙᴏᴛ</i>\n\n"
        f"• 🎵 <b>Fastest VC Music &amp; Video Bot (Assistant ID Auto-Join)</b>\n• 🛡 <b>Smart Moderation &amp; Premium Welcome</b>\n"
        f"• 🥷 <b>Chor-Police (Raja Mantri), 50+50 Truth/Dare, TTT, WordChain</b>\n"
        f"• 💰 <b>XP Levels, Coins, Shop, Rob, Bet &amp; Leaderboard</b>\n"
        f"• 🛠 <b>Img2PDF, MergePDF, Sticker, Meme, TTS, QR, Wiki, Weather</b>\n"
        f"• 🔥 <b>Confessions, Giveaways, Reminders, Pomodoro &amp; Whisper</b>\n\n"
        f"👇 <b>ɴᴇᴇᴄʜᴇ ʙᴜᴛᴛᴏɴs sᴇ ᴄᴏᴍᴍᴀɴᴅs ᴇxᴘʟᴏʀᴇ ᴋᴀʀᴏ!</b>\n"
        f"{LINE}\n"
        f"⚜️ <b>{BRAND}</b>"
    ),
    "games": (
        f"🎮 <b>ɢᴀᴍᴇs &amp; ғᴜɴ ᴍᴇɴᴜ</b>\n"
        f"{LINE}\n"
        f"• <code>/chorpolice</code> — 👑 Raja Mantri Chor Sipahi (4-Player Interactive)\n"
        f"• <code>/td</code> — 🔥 Truth or Dare (50 Truths + 50 Dares, No Repeats!)\n"
        f"• <code>/truth</code> | <code>/dare</code> — Instant Truth ya Dare\n"
        f"• <code>/spin</code> — 🍾 Spin the Bottle (Random player picker)\n"
        f"• <code>/ttt</code> — ❌⭕ Multiplayer Tic-Tac-Toe (+150 🪙)\n"
        f"• <code>/rps [bet]</code> — 🪨📄✂️ Rock Paper Scissors\n"
        f"• <code>/wordchain</code> — 🔤 Group Word Chain Game\n"
        f"• <code>/couple</code> — 💑 Couple of the Day\n"
        f"• <code>/ship</code> — ❤️ Love Meter (reply or tag)\n"
        f"• <code>/roast</code> | <code>/compliment</code> — Savage Roast / Tareef\n"
        f"• <code>/afk [reason]</code> — 💤 AFK Status\n"
        f"{LINE}"
    ),
    "mod": (
        f"🛡 <b>ɢʀᴏᴜᴘ ᴍᴏᴅᴇʀᴀᴛɪᴏɴ ᴍᴇɴᴜ</b>\n"
        f"{LINE}\n"
        f"• <code>/settings</code> — ⚙️ Live Toggle Panel (Welcome, Anti-Link, Anti-Spam, BadWords, NightMode)\n"
        f"• <code>/warn</code> | <code>/unwarn</code> — 3 Warns = Auto-Mute\n"
        f"• <code>/mute [mins]</code> | <code>/unmute</code> — Mute/Unmute member\n"
        f"• <code>/kick</code> | <code>/ban</code> | <code>/unban</code> — Group actions\n"
        f"• <code>/purge</code> — Reply karke bulk messages delete karo\n"
        f"• <code>/pin</code> — Reply karke message pin karo\n"
        f"• <code>/rules</code> | <code>/setrules &lt;text&gt;</code> — Group rules\n"
        f"• <code>/filter &lt;word&gt; &lt;reply&gt;</code> | <code>/stop &lt;word&gt;</code> | <code>/filters</code>\n"
        f"{LINE}"
    ),
    "eco": (
        f"💰 <b>ᴇᴄᴏɴᴏᴍʏ &amp; ʟᴇᴠᴇʟs ᴍᴇɴᴜ</b>\n"
        f"{LINE}\n"
        f"• <code>/profile</code> — 🪪 Apna XP, Level, Coins &amp; Title dekho\n"
        f"• <code>/daily</code> — 🎁 +500 Daily Bonus Coins\n"
        f"• <code>/work</code> — 💼 Kaam karke coins kamao\n"
        f"• <code>/rob</code> — 🥷 Kisi ko reply karke coins churao (risky!)\n"
        f"• <code>/bet &lt;amount&gt;</code> — 🎲 Double or Nothing bet\n"
        f"• <code>/pay &lt;amount&gt;</code> — 💸 Reply karke coins bhejo\n"
        f"• <code>/shop</code> — 🛒 Custom Titles &amp; Badges kharido\n"
        f"• <code>/leaderboard</code> — 🏆 Top Coins &amp; Top XP\n"
        f"{LINE}"
    ),
    "utils": (
        f"🛠 <b>ᴅᴀɪʟʏ ᴜᴛɪʟɪᴛʏ &amp; ᴍᴇᴅɪᴀ ᴛᴏᴏʟᴋɪᴛ</b>\n"
        f"{LINE}\n"
        f"• <code>/img2pdf</code> → photos bhejo → <code>/donepdf</code> — Images to PDF\n"
        f"• <code>/mergepdf</code> → PDFs bhejo → <code>/donemerge</code> — Merge PDFs\n"
        f"• <code>/sticker</code> (reply photo) | <code>/toimg</code> (reply sticker)\n"
        f"• <code>/meme top | bottom</code> (reply photo) — Instant Meme Maker\n"
        f"• <code>/tts &lt;text&gt;</code> — 🎙 Hindi/English Voice Note\n"
        f"• <code>/qr &lt;text&gt;</code> — 📱 QR Code Generator\n"
        f"• <code>/wiki &lt;topic&gt;</code> | <code>/weather &lt;city&gt;</code>\n"
        f"• <code>/calc &lt;expr&gt;</code> | <code>/pass [len]</code> | <code>/tr &lt;lang&gt; &lt;text&gt;</code>\n"
        f"• <code>/remind 10m &lt;msg&gt;</code> — ⏰ Async Reminder\n"
        f"• <code>/todo add/list/done</code> | <code>/note save/get/list</code>\n"
        f"• <b>Inline Whisper:</b> Type <code>@bot @user secret msg</code> in any chat!\n"
        f"{LINE}"
    ),
    "engage": (
        f"🔥 <b>ᴇɴɢᴀɢᴇᴍᴇɴᴛ &amp; ᴄʀᴇᴀᴛᴏʀ ᴛᴏᴏʟs</b>\n"
        f"{LINE}\n"
        f"• <code>/confess &lt;group_id&gt; &lt;text&gt;</code> — 💌 Anonymous Confession (DM bot)\n"
        f"• <code>/confesslink</code> — Group mein Confession button post karo\n"
        f"• <code>/giveaway 5m &lt;prize&gt;</code> — 🎉 Live Countdown Giveaway\n"
        f"• <code>/pomodoro [mins]</code> — 🍅 Study Focus Timer (+XP reward)\n"
        f"• <code>/stats</code> | <code>/broadcast &lt;msg&gt;</code> — 👑 Owner Commands\n"
        f"{LINE}"
    ),
    "music": (
        f"🎵 <b>ғᴀsᴛᴇsᴛ ᴠᴄ ᴍᴜsɪᴄ &amp; ᴠɪᴅᴇᴏ ᴍᴇɴᴜ</b>\n"
        f"{LINE}\n"
        f"• <code>/play &lt;song/url&gt;</code> — 🎧 VC mein Audio Song play karo\n"
        f"• <code>/vplay &lt;video/url&gt;</code> (ya <code>/vply</code>) — 🎬 VC mein Video Song play karo\n"
        f"• <code>/pause</code> | <code>/resume</code> — ⏸ Pause / ▶️ Resume\n"
        f"• <code>/skip</code> — ⏭ Next song par skip karo\n"
        f"• <code>/stop</code> (ya <code>/end</code>) — ⏹ VC band karo &amp; queue clear\n"
        f"• <code>/queue</code> — 📜 Upcoming songs ki list\n"
        f"• <code>/np</code> — 🎶 Now Playing + Live Control Buttons\n"
        f"• <code>/loop</code> — 🔁 Current song loop ON/OFF\n"
        f"• <code>/volume &lt;1-200&gt;</code> — 🔊 VC Volume adjust karo\n"
        f"{LINE}"
    ),
}


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if user:
        db.ensure_user(user.id, user.first_name, user.username or "")
    # Deep-link confession helper: /start confess_<chat_id>
    if context.args and context.args[0].startswith("confess_"):
        target_id = context.args[0].replace("confess_", "")
        await update.effective_message.reply_html(
            f"💌 <b>ᴀɴᴏɴʏᴍᴏᴜs ᴄᴏɴғᴇssɪᴏɴ ᴍᴏᴅᴇ</b>\n{LINE}\n"
            f"Apna secret confession bhejne ke liye ye command likho:\n"
            f"<code>/confess {html.escape(target_id)} Apna secret message yahan likho</code>\n\n"
            f"🔒 <i>Tumhara naam kisi ko nahi dikhega!</i>"
        )
        return

    bot_me = await context.bot.get_me()
    await update.effective_message.reply_html(
        HELP_PAGES["main"],
        reply_markup=start_keyboard(bot_me.username or ""),
    )


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await cmd_start(update, context)


async def cb_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    page = query.data.split(":", 1)[1]
    bot_me = await context.bot.get_me()
    if page == "main":
        kb = start_keyboard(bot_me.username or "")
    else:
        kb = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("🎵 ᴍᴜsɪᴄ", callback_data="help:music"),
                InlineKeyboardButton("🎮 ɢᴀᴍᴇs", callback_data="help:games"),
                InlineKeyboardButton("🛡 ᴍᴏᴅ", callback_data="help:mod"),
            ],
            [
                InlineKeyboardButton("💰 ᴇᴄᴏ", callback_data="help:eco"),
                InlineKeyboardButton("🛠 ᴜᴛɪʟs", callback_data="help:utils"),
                InlineKeyboardButton("🔥 ᴇɴɢᴀɢᴇ", callback_data="help:engage"),
            ],
            [
                InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴍᴀɪɴ", callback_data="help:main"),
            ],
        ])
    try:
        await query.edit_message_text(
            HELP_PAGES.get(page, HELP_PAGES["main"]),
            parse_mode=ParseMode.HTML,
            reply_markup=kb,
        )
    except BadRequest:
        pass


# ==============================================================================
#  1. PREMIUM WELCOME & GOODBYE SYSTEM
# ==============================================================================
async def on_chat_member_update(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cmu = update.chat_member
    if not cmu:
        return
    chat = cmu.chat
    if chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP):
        return

    old_status = cmu.old_chat_member.status
    new_status = cmu.new_chat_member.status
    member_user = cmu.new_chat_member.user
    if member_user.is_bot:
        return

    g = db.ensure_group(chat.id, chat.title or "Group")

    # Member Joined
    was_out = old_status in (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED)
    is_in = new_status in (ChatMemberStatus.MEMBER, ChatMemberStatus.RESTRICTED)
    if was_out and is_in and g["welcome_on"]:
        db.ensure_user(member_user.id, member_user.first_name, member_user.username or "")
        db.touch_member(chat.id, member_user.id, member_user.first_name, member_user.username or "")
        try:
            count = await context.bot.get_chat_member_count(chat.id)
        except TelegramError:
            count = "?"
        now_str = datetime.datetime.now().strftime("%d %b %Y • %I:%M %p")
        uname = f"@{html.escape(member_user.username)}" if member_user.username else "ɴᴏ ᴜsᴇʀɴᴀᴍᴇ"
        welcome_text = (
            f"✨ <b>𝐖𝐞𝐥𝐜𝐨𝐦𝐞</b>  •  <b>{BRAND}</b>\n\n"
            f"<blockquote>🥂 <b>𝐇𝐞𝐲</b> {mention_html(member_user.id, member_user.first_name)}!\n"
            f"𝐖𝐞𝐥𝐜𝐨𝐦𝐞 𝐭𝐨 <b>{html.escape(chat.title or 'Group')}</b></blockquote>\n\n"
            f"👤 <b>𝐍𝐚𝐦𝐞 :</b> {html.escape(member_user.first_name)}\n"
            f"🏷 <b>𝐔𝐬𝐞𝐫 :</b> {uname}\n"
            f"🆔 <b>𝐈𝐃 :</b> <code>{member_user.id}</code>\n"
            f"👥 <b>𝐌𝐞𝐦𝐛𝐞𝐫 :</b> <code>#{count}</code>\n"
            f"🕒 <b>𝐉𝐨𝐢𝐧𝐞𝐝 :</b> <code>{now_str}</code>\n\n"
            f"🌟 <i>𝐄𝐧𝐣𝐨𝐲 𝐭𝐡𝐞 𝐯𝐢𝐛𝐞, 𝐩𝐥𝐚𝐲 𝐠𝐚𝐦𝐞𝐬 &amp; 𝐦𝐮𝐬𝐢𝐜!</i>"
        )
        kb = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("🎵 ᴍᴜsɪᴄ", callback_data="help:music"),
                InlineKeyboardButton("🎮 ɢᴀᴍᴇs", callback_data="help:games"),
                InlineKeyboardButton("🛡 ᴍᴏᴅ", callback_data="help:mod"),
            ],
            [
                InlineKeyboardButton("💰 ᴇᴄᴏ", callback_data="help:eco"),
                InlineKeyboardButton("🛠 ᴜᴛɪʟs", callback_data="help:utils"),
                InlineKeyboardButton("🔥 ᴇɴɢᴀɢᴇ", callback_data="help:engage"),
            ],
            [
                InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴍᴀɪɴ", callback_data="help:main"),
            ],
        ])
    try:
        await query.edit_message_text(
            HELP_PAGES.get(page, HELP_PAGES["main"]),
            parse_mode=ParseMode.HTML,
            reply_markup=kb,
        )
    except BadRequest:
        pass


# ==============================================================================
#  1. PREMIUM WELCOME & GOODBYE SYSTEM
# ==============================================================================
async def on_chat_member_update(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cmu = update.chat_member
    if not cmu:
        return
    chat = cmu.chat
    if chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP):
        return

    old_status = cmu.old_chat_member.status
    new_status = cmu.new_chat_member.status
    member_user = cmu.new_chat_member.user
    if member_user.is_bot:
        return

    g = db.ensure_group(chat.id, chat.title or "Group")

    # Member Joined
    was_out = old_status in (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED)
    is_in = new_status in (ChatMemberStatus.MEMBER, ChatMemberStatus.RESTRICTED)
    if was_out and is_in and g["welcome_on"]:
        db.ensure_user(member_user.id, member_user.first_name, member_user.username or "")
        db.touch_member(chat.id, member_user.id, member_user.first_name, member_user.username or "")
        try:
            count = await context.bot.get_chat_member_count(chat.id)
        except TelegramError:
            count = "?"
        now_str = datetime.datetime.now().strftime("%d %b %Y • %I:%M %p")
        uname = f"@{html.escape(member_user.username)}" if member_user.username else "ɴᴏ ᴜsᴇʀɴᴀᴍᴇ"
        welcome_text = (
            f"✨ <b>ᴡ ᴇ ʟ ᴄ ᴏ ᴍ ᴇ</b> ✨\n"
            f"{LINE}\n"
            f"🥂 <b>ʜᴇʏ</b> {mention_html(member_user.id, member_user.first_name)}!\n"
            f"🏛 <b>ɢʀᴏᴜᴘ:</b> <code>{html.escape(chat.title or 'Group')}</code>\n\n"
            f"👤 <b>ɴᴀᴍᴇ:</b> {html.escape(member_user.first_name)}\n"
            f"🏷 <b>ᴜsᴇʀ:</b> {uname}\n"
            f"🆔 <b>ɪᴅ:</b> <code>{member_user.id}</code>\n"
            f"👥 <b>ᴍᴇᴍʙᴇʀ #:</b> <code>{count}</code>\n"
            f"🕒 <b>ᴊᴏɪɴᴇᴅ:</b> <code>{now_str}</code>\n"
            f"{LINE}\n"
            f"🌟 <i>ᴇɴᴊᴏʏ ᴛʜᴇ ᴠɪʙᴇ, ᴘʟᴀʏ ɢᴀᴍᴇs &amp; ᴍᴜsɪᴄ!</i>\n"
            f"⚜️ <b>{BRAND}</b>"
        )
        kb = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("📜 ʀᴜʟᴇs", callback_data="welcome:rules"),
                InlineKeyboardButton("🎮 ɢᴀᴍᴇs", callback_data="help:games"),
                InlineKeyboardButton("🎵 ᴍᴜsɪᴄ", callback_data="help:music"),
            ]
        ])
        pfp_file_id = None
        try:
            photos = await context.bot.get_user_profile_photos(member_user.id, limit=1)
            if photos and photos.total_count > 0:
                pfp_file_id = photos.photos[0][-1].file_id
        except TelegramError:
            pfp_file_id = None

        if pfp_file_id:
            await context.bot.send_photo(
                chat.id, photo=pfp_file_id, caption=welcome_text, parse_mode=ParseMode.HTML, reply_markup=kb
            )
        else:
            await context.bot.send_message(
                chat.id, welcome_text, parse_mode=ParseMode.HTML, reply_markup=kb
            )

    # Member Left
    elif not was_out and new_status in (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED) and g["goodbye_on"]:
        await context.bot.send_message(
            chat.id,
            f"👋 <b>ɢᴏᴏᴅʙʏᴇ</b> {mention_html(member_user.id, member_user.first_name)}!\n"
            f"<i>ʜᴏᴘᴇ ᴛᴏ sᴇᴇ ʏᴏᴜ ᴀɢᴀɪɴ sᴏᴏɴ.</i>",
            parse_mode=ParseMode.HTML,
        )


async def cb_welcome_rules(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    chat = update.effective_chat
    g = db.ensure_group(chat.id, chat.title or "")
    await query.answer(f"📜 Rules:\n{g['rules'][:180]}", show_alert=True)


# ==============================================================================
#  2. GROUP MODERATION, SETTINGS PANEL & CUSTOM FILTERS
# ==============================================================================
def build_settings_kb(g: sqlite3.Row) -> InlineKeyboardMarkup:
    def st(v: int) -> str:
        return "✅ ᴏɴ" if v else "❌ ᴏғғ"

    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(f"✨ Welcome: {st(g['welcome_on'])}", callback_data="set:welcome_on"),
            InlineKeyboardButton(f"👋 Goodbye: {st(g['goodbye_on'])}", callback_data="set:goodbye_on"),
        ],
        [
            InlineKeyboardButton(f"🔗 Anti-Link: {st(g['antilink_on'])}", callback_data="set:antilink_on"),
            InlineKeyboardButton(f"⚡ Anti-Spam: {st(g['antispam_on'])}", callback_data="set:antispam_on"),
        ],
        [
            InlineKeyboardButton(f"🤬 BadWords: {st(g['badwords_on'])}", callback_data="set:badwords_on"),
            InlineKeyboardButton(f"🌙 NightMode: {st(g['nightmode_on'])}", callback_data="set:nightmode_on"),
        ],
        [
            InlineKeyboardButton(f"💌 Confessions: {st(g['confess_on'])}", callback_data="set:confess_on"),
        ],
    ])


async def cmd_settings(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    if chat.type == ChatType.PRIVATE:
        await update.effective_message.reply_html("ℹ️ Ye command sirf groups mein kaam karta hai.")
        return
    if not await is_chat_admin(update, context):
        await update.effective_message.reply_html("⛔ Sirf group admins settings change kar sakte hain.")
        return
    g = db.ensure_group(chat.id, chat.title or "")
    await update.effective_message.reply_html(
        f"⚙️ <b>ɢʀᴏᴜᴘ ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ</b>\n{LINE}\n"
        f"🏛 <b>{html.escape(chat.title or 'Group')}</b>\n"
        f"<i>Kisi bhi button par tap karke ON/OFF toggle karo:</i>",
        reply_markup=build_settings_kb(g),
    )


async def cb_settings(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if not await is_chat_admin(update, context, query.from_user.id):
        await query.answer("⛔ Sirf admins change kar sakte hain!", show_alert=True)
        return
    col = query.data.split(":", 1)[1]
    new_val = db.toggle_group_setting(update.effective_chat.id, col)
    g = db.ensure_group(update.effective_chat.id, update.effective_chat.title or "")
    await query.answer(f"Updated! Now {'ON ✅' if new_val else 'OFF ❌'}")
    try:
        await query.edit_message_reply_markup(reply_markup=build_settings_kb(g))
    except BadRequest:
        pass


async def cmd_rules(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    g = db.ensure_group(update.effective_chat.id, update.effective_chat.title or "")
    await update.effective_message.reply_html(
        f"📜 <b>ɢʀᴏᴜᴘ ʀᴜʟᴇs</b>\n{LINE}\n{html.escape(g['rules'])}"
    )


async def cmd_setrules(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await is_chat_admin(update, context):
        await update.effective_message.reply_html("⛔ Sirf admins rules set kar sakte hain.")
        return
    if not context.args:
        await update.effective_message.reply_html("Usage: <code>/setrules 1. Be nice...</code>")
        return
    rules_text = " ".join(context.args)
    db.ensure_group(update.effective_chat.id, update.effective_chat.title or "")
    db.conn.execute("UPDATE groups SET rules = ? WHERE chat_id = ?", (rules_text, update.effective_chat.id))
    db.conn.commit()
    await update.effective_message.reply_html(f"✅ Group rules update ho gaye!")


async def _get_target_from_reply(update: Update) -> Optional[Tuple[int, str]]:
    msg = update.effective_message
    if msg and msg.reply_to_message and msg.reply_to_message.from_user:
        u = msg.reply_to_message.from_user
        return u.id, u.first_name
    return None


async def cmd_warn(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await is_chat_admin(update, context):
        await update.effective_message.reply_html("⛔ Admin only command!")
        return
    target = await _get_target_from_reply(update)
    if not target:
        await update.effective_message.reply_html("ℹ️ Kisi user ke message par reply karke <code>/warn [reason]</code> likho.")
        return
    uid, uname = target
    if await is_chat_admin(update, context, uid):
        await update.effective_message.reply_html("😅 Admin ko warn nahi kar sakte!")
        return
    chat_id = update.effective_chat.id
    row = db.conn.execute("SELECT count FROM warns WHERE chat_id=? AND user_id=?", (chat_id, uid)).fetchone()
    cnt = (row["count"] if row else 0) + 1
    db.conn.execute(
        "INSERT INTO warns(chat_id, user_id, count) VALUES(?,?,?) ON CONFLICT(chat_id,user_id) DO UPDATE SET count=?",
        (chat_id, uid, cnt, cnt),
    )
    db.conn.commit()
    reason = " ".join(context.args) if context.args else "Rule violation"
    if cnt >= 3:
        db.conn.execute("UPDATE warns SET count=0 WHERE chat_id=? AND user_id=?", (chat_id, uid))
        db.conn.commit()
        try:
            until = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=10)
            await context.bot.restrict_chat_member(
                chat_id, uid, ChatPermissions(can_send_messages=False), until_date=until
            )
            await update.effective_message.reply_html(
                f"🔇 {mention_html(uid, uname)} ko <b>3/3 Warns</b> mil gaye!\n"
                f"⏳ <b>10 minutes</b> ke liye Auto-Mute kar diya gaya."
            )
        except TelegramError as e:
            await update.effective_message.reply_html(f"⚠️ Mute nahi kar paya (Bot ko admin rights do): <code>{html.escape(str(e))}</code>")
    else:
        await update.effective_message.reply_html(
            f"⚠️ {mention_html(uid, uname)} ko warning mili! <b>({cnt}/3)</b>\n"
            f"📝 <b>Reason:</b> {html.escape(reason)}"
        )


async def cmd_unwarn(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await is_chat_admin(update, context):
        return
    target = await _get_target_from_reply(update)
    if not target:
        await update.effective_message.reply_html("ℹ️ User ke message par reply karke <code>/unwarn</code> likho.")
        return
    uid, uname = target
    db.conn.execute("DELETE FROM warns WHERE chat_id=? AND user_id=?", (update.effective_chat.id, uid))
    db.conn.commit()
    await update.effective_message.reply_html(f"✅ {mention_html(uid, uname)} ke saare warns clear ho gaye!")


async def cmd_mute(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await is_chat_admin(update, context):
        return
    target = await _get_target_from_reply(update)
    if not target:
        await update.effective_message.reply_html("ℹ️ Reply karke <code>/mute [minutes]</code> likho.")
        return
    uid, uname = target
    mins = int(context.args[0]) if (context.args and context.args[0].isdigit()) else 15
    until = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=mins)
    try:
        await context.bot.restrict_chat_member(
            update.effective_chat.id, uid, ChatPermissions(can_send_messages=False), until_date=until
        )
        await update.effective_message.reply_html(f"🔇 {mention_html(uid, uname)} muted for <b>{mins} mins</b>.")
    except TelegramError as e:
        await update.effective_message.reply_html(f"❌ Failed: <code>{html.escape(str(e))}</code>")


async def cmd_unmute(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await is_chat_admin(update, context):
        return
    target = await _get_target_from_reply(update)
    if not target:
        await update.effective_message.reply_html("ℹ️ Reply karke <code>/unmute</code> likho.")
        return
    uid, uname = target
    try:
        await context.bot.restrict_chat_member(
            update.effective_chat.id,
            uid,
            ChatPermissions(
                can_send_messages=True,
                can_send_other_messages=True,
                can_add_web_page_previews=True,
                can_send_polls=True,
            ),
        )
        await update.effective_message.reply_html(f"🔊 {mention_html(uid, uname)} unmuted!")
    except TelegramError as e:
        await update.effective_message.reply_html(f"❌ Failed: <code>{html.escape(str(e))}</code>")


async def cmd_kick(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await is_chat_admin(update, context):
        return
    target = await _get_target_from_reply(update)
    if not target:
        await update.effective_message.reply_html("ℹ️ Reply karke <code>/kick</code> likho.")
        return
    uid, uname = target
    try:
        await context.bot.ban_chat_member(update.effective_chat.id, uid)
        await context.bot.unban_chat_member(update.effective_chat.id, uid)
        await update.effective_message.reply_html(f"👢 {mention_html(uid, uname)} kicked from group!")
    except TelegramError as e:
        await update.effective_message.reply_html(f"❌ Failed: <code>{html.escape(str(e))}</code>")


async def cmd_ban(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await is_chat_admin(update, context):
        return
    target = await _get_target_from_reply(update)
    if not target:
        await update.effective_message.reply_html("ℹ️ Reply karke <code>/ban</code> likho.")
        return
    uid, uname = target
    try:
        await context.bot.ban_chat_member(update.effective_chat.id, uid)
        await update.effective_message.reply_html(f"🚫 {mention_html(uid, uname)} banned permanently!")
    except TelegramError as e:
        await update.effective_message.reply_html(f"❌ Failed: <code>{html.escape(str(e))}</code>")


async def cmd_unban(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await is_chat_admin(update, context):
        return
    target = await _get_target_from_reply(update)
    uid = target[0] if target else (int(context.args[0]) if context.args and context.args[0].isdigit() else None)
    if not uid:
        await update.effective_message.reply_html("ℹ️ Reply karo ya <code>/unban &lt;user_id&gt;</code> likho.")
        return
    try:
        await context.bot.unban_chat_member(update.effective_chat.id, uid)
        await update.effective_message.reply_html(f"✅ User <code>{uid}</code> unbanned!")
    except TelegramError as e:
        await update.effective_message.reply_html(f"❌ Failed: <code>{html.escape(str(e))}</code>")


async def cmd_purge(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await is_chat_admin(update, context):
        return
    msg = update.effective_message
    if not msg.reply_to_message:
        await msg.reply_html("ℹ️ Jahan se delete karna hai us message par reply karke <code>/purge</code> likho.")
        return
    start_id = msg.reply_to_message.message_id
    end_id = msg.message_id
    ids = list(range(start_id, min(end_id + 1, start_id + 100)))
    deleted = 0
    for mid in ids:
        try:
            await context.bot.delete_message(update.effective_chat.id, mid)
            deleted += 1
        except TelegramError:
            pass
    notice = await context.bot.send_message(
        update.effective_chat.id, f"🧹 <b>{deleted}</b> messages purged! ⚜️ <b>{BRAND}</b>", parse_mode=ParseMode.HTML
    )
    await asyncio.sleep(3)
    try:
        await notice.delete()
    except TelegramError:
        pass


async def cmd_pin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await is_chat_admin(update, context):
        return
    if not update.effective_message.reply_to_message:
        await update.effective_message.reply_html("ℹ️ Message par reply karke <code>/pin</code> likho.")
        return
    try:
        await update.effective_message.reply_to_message.pin(disable_notification=False)
        await update.effective_message.reply_html("📌 Message pinned!")
    except TelegramError as e:
        await update.effective_message.reply_html(f"❌ Failed: <code>{html.escape(str(e))}</code>")


async def cmd_filter(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await is_chat_admin(update, context):
        return
    if len(context.args) < 2:
        await update.effective_message.reply_html("Usage: <code>/filter trigger_word reply text here</code>")
        return
    trig = context.args[0].lower()
    reply_txt = " ".join(context.args[1:])
    db.conn.execute(
        "INSERT INTO filters(chat_id, trigger, reply) VALUES(?,?,?) ON CONFLICT(chat_id,trigger) DO UPDATE SET reply=?",
        (update.effective_chat.id, trig, reply_txt, reply_txt),
    )
    db.conn.commit()
    await update.effective_message.reply_html(f"✅ Filter saved for <code>{html.escape(trig)}</code>!")


async def cmd_stop_filter(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await is_chat_admin(update, context) or not context.args:
        return
    trig = context.args[0].lower()
    db.conn.execute("DELETE FROM filters WHERE chat_id=? AND trigger=?", (update.effective_chat.id, trig))
    db.conn.commit()
    await update.effective_message.reply_html(f"🗑 Filter <code>{html.escape(trig)}</code> removed!")


async def cmd_list_filters(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    rows = db.conn.execute("SELECT trigger FROM filters WHERE chat_id=?", (update.effective_chat.id,)).fetchall()
    if not rows:
        await update.effective_message.reply_html("📭 Is group mein koi custom filter nahi hai.")
        return
    items = "\n".join(f"• <code>{html.escape(r['trigger'])}</code>" for r in rows)
    await update.effective_message.reply_html(f"📌 <b>ᴀᴄᴛɪᴠᴇ ғɪʟᴛᴇʀs</b>\n{LINE}\n{items}")


# ==============================================================================
#  3. ECONOMY, LEVELING & SHOP
# ==============================================================================
async def cmd_profile(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    target = update.effective_message.reply_to_message.from_user if (
        update.effective_message.reply_to_message and update.effective_message.reply_to_message.from_user
    ) else update.effective_user
    row = db.ensure_user(target.id, target.first_name, target.username or "")
    lvl = row["level"]
    xp = row["xp"]
    cur_lvl_xp = ((lvl - 1) ** 2) * 50
    next_lvl_xp = (lvl ** 2) * 50
    pct = int(((xp - cur_lvl_xp) / max(1, next_lvl_xp - cur_lvl_xp)) * 100)
    bar = progress_bar(pct)
    await update.effective_message.reply_html(
        f"🪪 <b>ᴘʟᴀʏᴇʀ ᴘʀᴏғɪʟᴇ ᴄᴀʀᴅ</b>\n{LINE}\n"
        f"👤 <b>ɴᴀᴍᴇ:</b> {mention_html(target.id, target.first_name)}\n"
        f"🎖 <b>ᴛɪᴛʟᴇ:</b> {html.escape(row['title'])}\n"
        f"⭐ <b>ʟᴇᴠᴇʟ:</b> <code>{lvl}</code>  |  ⚡ <b>xᴘ:</b> <code>{xp}/{next_lvl_xp}</code>\n"
        f"📊 <code>[{bar}] {pct}%</code>\n"
        f"🪙 <b>ᴄᴏɪɴs:</b> <code>{row['coins']:,}</code>\n"
        f"{LINE}"
    )


async def cmd_daily(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    u = update.effective_user
    row = db.ensure_user(u.id, u.first_name, u.username or "")
    now = time.time()
    rem = int(86400 - (now - row["daily_ts"]))
    if rem > 0:
        await update.effective_message.reply_html(f"⏳ Daily bonus already claimed! Wapas aao <b>{format_duration(rem)}</b> baad.")
        return
    bonus = 500 + (row["level"] * 25)
    db.conn.execute("UPDATE users SET coins = coins + ?, daily_ts = ? WHERE user_id = ?", (bonus, now, u.id))
    db.conn.commit()
    await update.effective_message.reply_html(
        f"🎁 <b>ᴅᴀɪʟʏ ʀᴇᴡᴀʀᴅ ᴄʟᴀɪᴍᴇᴅ!</b>\n"
        f"🪙 Tumhe mile <b>+{bonus} Coins</b>! (Level bonus included)"
    )


async def cmd_work(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    u = update.effective_user
    row = db.ensure_user(u.id, u.first_name, u.username or "")
    now = time.time()
    rem = int(3600 - (now - row["work_ts"]))
    if rem > 0:
        await update.effective_message.reply_html(f"😮‍💨 Thoda rest karo! Agla work <b>{format_duration(rem)}</b> baad.")
        return
    jobs = [
        "Python bot bug fix kiya",
        "Chai ka thela chalaya",
        "Meme page handle kiya",
        "Crypto chart dekh kar genius bana",
        "Group admin ki madad ki",
        "Gaming tournament jeeta",
    ]
    earned = random.randint(150, 350)
    db.conn.execute("UPDATE users SET coins = coins + ?, work_ts = ? WHERE user_id = ?", (earned, now, u.id))
    db.conn.commit()
    await update.effective_message.reply_html(
        f"💼 Tumne <i>{random.choice(jobs)}</i> aur kamaye <b>+{earned} 🪙 Coins</b>!"
    )


async def cmd_rob(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    u = update.effective_user
    target = await _get_target_from_reply(update)
    if not target or target[0] == u.id:
        await update.effective_message.reply_html("🥷 Kisi doosre user ke message par reply karke <code>/rob</code> likho!")
        return
    tid, tname = target
    me = db.ensure_user(u.id, u.first_name, u.username or "")
    vic = db.ensure_user(tid, tname)
    now = time.time()
    rem = int(1800 - (now - me["rob_ts"]))
    if rem > 0:
        await update.effective_message.reply_html(f"🚓 Police ghoom rahi hai! Agli chori <b>{format_duration(rem)}</b> baad.")
        return
    if vic["coins"] < 100:
        await update.effective_message.reply_html(f"😅 {html.escape(tname)} ke paas churaane layak coins hi nahi hain!")
        return
    db.conn.execute("UPDATE users SET rob_ts = ? WHERE user_id = ?", (now, u.id))
    if random.random() < 0.48:
        steal = random.randint(50, max(60, int(vic["coins"] * 0.25)))
        db.add_coins(tid, -steal)
        db.add_coins(u.id, steal)
        await update.effective_message.reply_html(
            f"🥷 <b>ᴄʜᴏʀɪ sᴜᴄᴄᴇssғᴜʟ!</b>\n"
            f"{mention_html(u.id, u.first_name)} ne {mention_html(tid, tname)} ki jeb se <b>{steal} 🪙 Coins</b> uda liye!"
        )
    else:
        fine = min(me["coins"], random.randint(80, 180))
        db.add_coins(u.id, -fine)
        db.add_coins(tid, fine)
        await update.effective_message.reply_html(
            f"🚓 <b>ᴘᴀᴋᴅᴇ ɢᴀʏᴇ!</b>\n"
            f"{mention_html(u.id, u.first_name)} chori karte pakda gaya aur {mention_html(tid, tname)} ko <b>{fine} 🪙 fine</b> dena pada!"
        )


async def cmd_bet(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    u = update.effective_user
    me = db.ensure_user(u.id, u.first_name, u.username or "")
    if not context.args or not context.args[0].isdigit():
        await update.effective_message.reply_html("🎲 Usage: <code>/bet 100</code>")
        return
    amt = int(context.args[0])
    if amt <= 0 or amt > me["coins"]:
        await update.effective_message.reply_html(f"❌ Valid amount daalo! Tumhare paas <b>{me['coins']} 🪙</b> hain.")
        return
    if random.random() < 0.48:
        new_bal = db.add_coins(u.id, amt)
        await update.effective_message.reply_html(
            f"🎰 <b>ᴊᴀᴄᴋᴘᴏᴛ!</b> Tum jeete <b>+{amt} 🪙</b>!\n💰 Balance: <code>{new_bal:,}</code>"
        )
    else:
        new_bal = db.add_coins(u.id, -amt)
        await update.effective_message.reply_html(
            f"💸 <b>ʜᴀᴀʀ ɢᴀʏᴇ!</b> Tumne <b>-{amt} 🪙</b> gawa diye.\n💰 Balance: <code>{new_bal:,}</code>"
        )


async def cmd_pay(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    u = update.effective_user
    target = await _get_target_from_reply(update)
    if not target or target[0] == u.id or not context.args or not context.args[0].isdigit():
        await update.effective_message.reply_html("💸 Kisi ko reply karke likho: <code>/pay 100</code>")
        return
    amt = int(context.args[0])
    me = db.ensure_user(u.id, u.first_name, u.username or "")
    if amt <= 0 or amt > me["coins"]:
        await update.effective_message.reply_html("❌ Itne coins tumhare paas nahi hain!")
        return
    db.add_coins(u.id, -amt)
    db.add_coins(target[0], amt)
    await update.effective_message.reply_html(
        f"💸 {mention_html(u.id, u.first_name)} ne {mention_html(target[0], target[1])} ko <b>{amt:,} 🪙 Coins</b> transfer kiye!"
    )


async def cmd_shop(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lines = [f"🛒 <b>ᴡɪᴢᴀʀᴅ ᴛɪᴛʟᴇ sʜᴏᴘ</b>\n{LINE}"]
    buttons = []
    for key, (label, price) in SHOP_ITEMS.items():
        lines.append(f"• {label} — <b>{price:,} 🪙</b>")
        buttons.append([InlineKeyboardButton(f"Buy {label} ({price} 🪙)", callback_data=f"shop:{key}")])
    lines.append(f"{LINE}")
    await update.effective_message.reply_html("\n".join(lines), reply_markup=InlineKeyboardMarkup(buttons))


async def cb_shop(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    key = query.data.split(":", 1)[1]
    if key not in SHOP_ITEMS:
        await query.answer("Invalid item!", show_alert=True)
        return
    label, price = SHOP_ITEMS[key]
    u = query.from_user
    row = db.ensure_user(u.id, u.first_name, u.username or "")
    if row["coins"] < price:
        await query.answer(f"❌ Kam coins! Chahiye {price} 🪙, tumhare paas {row['coins']} 🪙 hain.", show_alert=True)
        return
    db.conn.execute("UPDATE users SET coins = coins - ?, title = ? WHERE user_id = ?", (price, label, u.id))
    db.conn.commit()
    await query.answer(f"🎉 Mubarak ho! Ab tumhara title hai: {label}", show_alert=True)


async def cmd_leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = _render_lb("coins")
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("🪙 ᴛᴏᴘ ᴄᴏɪɴs", callback_data="lb:coins"),
        InlineKeyboardButton("⚡ ᴛᴏᴘ xᴘ", callback_data="lb:xp"),
    ]])
    await update.effective_message.reply_html(text, reply_markup=kb)


def _render_lb(mode: str) -> str:
    col = "coins" if mode == "coins" else "xp"
    icon = "🪙" if mode == "coins" else "⚡"
    title = "ᴛᴏᴘ ʀɪᴄʜ ᴘʟᴀʏᴇʀs" if mode == "coins" else "ᴛᴏᴘ xᴘ ʟᴇɢᴇɴᴅs"
    rows = db.conn.execute(f"SELECT first_name, level, {col} FROM users ORDER BY {col} DESC LIMIT 10").fetchall()
    medals = ["🥇", "🥈", "🥉"]
    lines = [f"🏆 <b>{title}</b>\n{LINE}"]
    for i, r in enumerate(rows, 1):
        m = medals[i - 1] if i <= 3 else f"<b>{i}.</b>"
        lines.append(f"{m} {html.escape(r['first_name'])} (Lv.{r['level']}) — <code>{r[col]:,}</code> {icon}")
    if not rows:
        lines.append("<i>Abhi koi player nahi hai!</i>")
    lines.append(f"{LINE}")
    return "\n".join(lines)


async def cb_leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    mode = query.data.split(":", 1)[1]
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("🪙 ᴛᴏᴘ ᴄᴏɪɴs", callback_data="lb:coins"),
        InlineKeyboardButton("⚡ ᴛᴏᴘ xᴘ", callback_data="lb:xp"),
    ]])
    try:
        await query.edit_message_text(_render_lb(mode), parse_mode=ParseMode.HTML, reply_markup=kb)
    except BadRequest:
        pass


# ==============================================================================
#  4. CHOR-POLICE (RAJA MANTRI CHOR SIPAHI) — 4-PLAYER INTERACTIVE GAME
# ==============================================================================
def _cp_lobby_text(game: Dict[str, Any]) -> str:
    plist = "\n".join(
        f"  {i}. {mention_html(uid, name)}"
        for i, (uid, name) in enumerate(game["players"].items(), 1)
    )
    return (
        f"👑 <b>ʀᴀᴊᴀ ᴍᴀɴᴛʀɪ ᴄʜᴏʀ sɪᴘᴀʜɪ</b> 🥷\n"
        f"{LINE}\n"
        f"🎮 <b>ʟᴏʙʙʏ ({len(game['players'])}/4 ᴘʟᴀʏᴇʀs)</b>\n"
        f"{plist or '  <i>Waiting for players...</i>'}\n\n"
        f"📜 <b>ʀᴜʟᴇs:</b>\n"
        f"• 👑 Raja = 1000 | 🧠 Mantri = 800 | 👮 Police = 500 | 🥷 Chor = 0\n"
        f"• Har player apna secret role <b>👁️ Check My Role</b> button se dekhega!\n"
        f"• Police ko 45s mein Chor pakadna hai — galat pakda toh Chor 500 pts chura lega!\n"
        f"• Total <b>{game['max_rounds']} Rounds</b> + Winner ko <b>+600 🪙 Bonus!</b>\n"
        f"{LINE}"
    )


def _cp_lobby_kb(chat_id: int, count: int) -> InlineKeyboardMarkup:
    row1 = [InlineKeyboardButton(f"➕ ᴊᴏɪɴ ({count}/4)", callback_data=f"cp:join:{chat_id}")]
    if count == 4:
        row1.append(InlineKeyboardButton("▶️ sᴛᴀʀᴛ ɢᴀᴍᴇ", callback_data=f"cp:start:{chat_id}"))
    return InlineKeyboardMarkup([
        row1,
        [InlineKeyboardButton("❌ ᴄᴀɴᴄᴇʟ", callback_data=f"cp:cancel:{chat_id}")],
    ])


async def cmd_chorpolice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    if chat.type == ChatType.PRIVATE:
        await update.effective_message.reply_html("🎮 Ye multiplayer game hai — isko kisi group mein khelo!")
        return
    if chat.id in CHOR_POLICE_GAMES:
        await update.effective_message.reply_html("⚠️ Is group mein Chor-Police game pehle se chal raha hai! Purana finish ya cancel karo.")
        return
    u = update.effective_user
    db.ensure_user(u.id, u.first_name, u.username or "")
    game = {
        "chat_id": chat.id,
        "host_id": u.id,
        "players": {u.id: u.first_name},
        "scores": {u.id: 0},
        "round": 0,
        "max_rounds": 3,
        "state": "lobby",
        "roles": {},
        "timer_task": None,
    }
    CHOR_POLICE_GAMES[chat.id] = game
    await update.effective_message.reply_html(
        _cp_lobby_text(game),
        reply_markup=_cp_lobby_kb(chat.id, 1),
    )


async def _cp_start_round(chat_id: int, context: ContextTypes.DEFAULT_TYPE, msg_edit=None) -> None:
    game = CHOR_POLICE_GAMES.get(chat_id)
    if not game:
        return
    game["round"] += 1
    game["state"] = "playing"
    pids = list(game["players"].keys())
    random.shuffle(pids)
    role_names = ["Raja", "Mantri", "Police", "Chor"]
    game["roles"] = dict(zip(pids, role_names))
    role_to_uid = {r: uid for uid, r in game["roles"].items()}
    raja_id = role_to_uid["Raja"]
    police_id = role_to_uid["Police"]
    suspects = [uid for uid in pids if uid not in (raja_id, police_id)]
    random.shuffle(suspects)

    text = (
        f"🔥 <b>ʀᴏᴜɴᴅ {game['round']}/{game['max_rounds']} — ᴄʜᴏʀ ᴘᴏʟɪᴄᴇ!</b>\n"
        f"{LINE}\n"
        f"👑 <b>ʀᴀᴊᴀ ʀᴇᴠᴇᴀʟᴇᴅ:</b> {mention_html(raja_id, game['players'][raja_id])} (+1000 pts)\n"
        f"👮 <b>ᴘᴏʟɪᴄᴇ ᴏɴ ᴅᴜᴛʏ:</b> {mention_html(police_id, game['players'][police_id])}\n\n"
        f"🕵️‍♂️ <i>Sab players <b>👁️ Check My Role</b> par tap karke apni parchi dekho!</i>\n"
        f"🚨 <b>Police ({html.escape(game['players'][police_id])})</b>: Neeche diye 2 suspects mein se <b>CHOR</b> kaun hai? (45s timer!)\n"
        f"{LINE}"
    )
    suspect_btns = [
        InlineKeyboardButton(f"🎯 Catch {game['players'][sid][:14]}", callback_data=f"cp:guess:{chat_id}:{sid}")
        for sid in suspects
    ]
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("👁️ ᴄʜᴇᴄᴋ ᴍʏ sᴇᴄʀᴇᴛ ʀᴏʟᴇ", callback_data=f"cp:role:{chat_id}")],
        suspect_btns,
    ])
    if msg_edit:
        sent = await msg_edit(text, parse_mode=ParseMode.HTML, reply_markup=kb)
    else:
        sent = await context.bot.send_message(chat_id, text, parse_mode=ParseMode.HTML, reply_markup=kb)

    # 45s timeout task
    cur_round = game["round"]

    async def _timeout() -> None:
        await asyncio.sleep(45)
        g = CHOR_POLICE_GAMES.get(chat_id)
        if g and g["state"] == "playing" and g["round"] == cur_round:
            await _cp_resolve_round(chat_id, context, guessed_uid=None, msg=sent)

    game["timer_task"] = asyncio.create_task(_timeout())


async def _cp_resolve_round(chat_id: int, context: ContextTypes.DEFAULT_TYPE, guessed_uid: Optional[int], msg=None) -> None:
    game = CHOR_POLICE_GAMES.get(chat_id)
    if not game or game["state"] != "playing":
        return
    game["state"] = "between"
    if game.get("timer_task"):
        game["timer_task"].cancel()

    role_to_uid = {r: uid for uid, r in game["roles"].items()}
    raja_id = role_to_uid["Raja"]
    mantri_id = role_to_uid["Mantri"]
    police_id = role_to_uid["Police"]
    chor_id = role_to_uid["Chor"]

    game["scores"][raja_id] += 1000
    game["scores"][mantri_id] += 800

    if guessed_uid is None:
        game["scores"][chor_id] += 500
        verdict = (
            f"⏰ <b>ᴛɪᴍᴇ's ᴜᴘ!</b> Police so gaya! 😴\n"
            f"🥷 Chor {mention_html(chor_id, game['players'][chor_id])} bhaag gaya aur <b>+500 pts</b> le uda!"
        )
    elif guessed_uid == chor_id:
        game["scores"][police_id] += 500
        db.add_coins(police_id, 100)
        verdict = (
            f"🚨 <b>ʙᴜsᴛᴇᴅ! ᴄʜᴏʀ ᴘᴀᴋᴅᴀ ɢᴀʏᴀ!</b>\n"
            f"👮 {mention_html(police_id, game['players'][police_id])} ne sahi pakda! (+500 pts &amp; +100 🪙)\n"
            f"🥷 {mention_html(chor_id, game['players'][chor_id])} jail gaya (0 pts)!"
        )
    else:
        game["scores"][chor_id] += 500
        db.add_coins(chor_id, 100)
        verdict = (
            f"😂 <b>ɢᴀʟᴀᴛ ɢᴜᴇss! ʙᴇᴄʜᴀʀᴀ ᴍᴀɴᴛʀɪ ᴘᴀᴋᴅᴀ ɢᴀʏᴀ!</b>\n"
            f"🥷 Asli Chor {mention_html(chor_id, game['players'][chor_id])} has kar bhaag gaya aur Police ke <b>+500 pts &amp; +100 🪙</b> chura liye!"
        )

    board = sorted(game["scores"].items(), key=lambda x: x[1], reverse=True)
    sb_lines = "\n".join(
        f"  {i}. {mention_html(uid, game['players'][uid])} — <b>{sc} pts</b>"
        for i, (uid, sc) in enumerate(board, 1)
    )

    if game["round"] >= game["max_rounds"]:
        winner_id, winner_pts = board[0]
        db.add_coins(winner_id, 600)
        db.add_xp(winner_id, 80)
        final_text = (
            f"🏁 <b>ɢᴀᴍᴇ ᴏᴠᴇʀ — ғɪɴᴀʟ ʀᴇsᴜʟᴛ!</b>\n{LINE}\n"
            f"{verdict}\n\n"
            f"🎭 <b>ʟᴀsᴛ ʀᴏᴜɴᴅ ʀᴏʟᴇs:</b>\n"
            f"👑 Raja: {html.escape(game['players'][raja_id])} | 🧠 Mantri: {html.escape(game['players'][mantri_id])}\n"
            f"👮 Police: {html.escape(game['players'][police_id])} | 🥷 Chor: {html.escape(game['players'][chor_id])}\n\n"
            f"🏆 <b>ғɪɴᴀʟ sᴄᴏʀᴇʙᴏᴀʀᴅ:</b>\n{sb_lines}\n\n"
            f"🎉 <b>ᴄʜᴀᴍᴘɪᴏɴ:</b> {mention_html(winner_id, game['players'][winner_id])} (<b>{winner_pts} pts</b>) → <b>+600 🪙 &amp; +80 XP!</b>\n"
            f"{LINE}"
        )
        CHOR_POLICE_GAMES.pop(chat_id, None)
        if msg:
            try:
                await msg.edit_text(final_text, parse_mode=ParseMode.HTML)
                return
            except TelegramError:
                pass
        await context.bot.send_message(chat_id, final_text, parse_mode=ParseMode.HTML)
    else:
        round_text = (
            f"📊 <b>ʀᴏᴜɴᴅ {game['round']} ʀᴇsᴜʟᴛ</b>\n{LINE}\n"
            f"{verdict}\n\n"
            f"🎭 <b>ʀᴏʟᴇs:</b> 👑 {html.escape(game['players'][raja_id])} | 🧠 {html.escape(game['players'][mantri_id])} | "
            f"👮 {html.escape(game['players'][police_id])} | 🥷 {html.escape(game['players'][chor_id])}\n\n"
            f"🏅 <b>sᴄᴏʀᴇʙᴏᴀʀᴅ:</b>\n{sb_lines}\n"
            f"{LINE}"
        )
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("➡️ ɴᴇxᴛ ʀᴏᴜɴᴅ", callback_data=f"cp:next:{chat_id}")]])
        if msg:
            try:
                await msg.edit_text(round_text, parse_mode=ParseMode.HTML, reply_markup=kb)
                return
            except TelegramError:
                pass
        await context.bot.send_message(chat_id, round_text, parse_mode=ParseMode.HTML, reply_markup=kb)


async def cb_chorpolice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    parts = query.data.split(":")
    action = parts[1]
    chat_id = int(parts[2])
    game = CHOR_POLICE_GAMES.get(chat_id)

    if not game:
        await query.answer("Game already ended or cancelled!", show_alert=True)
        return

    u = query.from_user
    if action == "join":
        if game["state"] != "lobby":
            await query.answer("Game already started!", show_alert=True)
            return
        if u.id in game["players"]:
            await query.answer("Tum pehle se joined ho!", show_alert=True)
            return
        if len(game["players"]) >= 4:
            await query.answer("Lobby full (4/4)!", show_alert=True)
            return
        db.ensure_user(u.id, u.first_name, u.username or "")
        game["players"][u.id] = u.first_name
        game["scores"][u.id] = 0
        await query.answer("✅ Joined Chor-Police!")
        await query.edit_message_text(
            _cp_lobby_text(game),
            parse_mode=ParseMode.HTML,
            reply_markup=_cp_lobby_kb(chat_id, len(game["players"])),
        )
    elif action == "start":
        if len(game["players"]) != 4:
            await query.answer("Exact 4 players chahiye!", show_alert=True)
            return
        if u.id not in game["players"]:
            await query.answer("Sirf joined players start kar sakte hain!", show_alert=True)
            return
        await query.answer("🎮 Starting Round 1...")
        await _cp_start_round(chat_id, context, msg_edit=query.edit_message_text)
    elif action == "cancel":
        if u.id != game["host_id"] and not await is_chat_admin(update, context, u.id):
            await query.answer("Sirf host ya admin cancel kar sakta hai!", show_alert=True)
            return
        if game.get("timer_task"):
            game["timer_task"].cancel()
        CHOR_POLICE_GAMES.pop(chat_id, None)
        await query.answer("Cancelled!")
        await query.edit_message_text(f"❌ Chor-Police game cancelled.", parse_mode=ParseMode.HTML)
    elif action == "role":
        role = game["roles"].get(u.id)
        if not role:
            await query.answer("Tum is game mein nahi ho!", show_alert=True)
            return
        role_info = {
            "Raja": "👑 Tum RAJA ho! (+1000 pts — chill karo!)",
            "Mantri": "🧠 Tum MANTRI ho! (+800 pts — chup rehna, Police confuse ho sakta hai!)",
            "Police": "👮 Tum POLICE ho! (+500 pts — sahi CHOR pakdo!)",
            "Chor": "🥷 Tum CHOR ho! (0 pts — agar Police galat guess kare toh tumhe 500 pts milenge!)",
        }
        await query.answer(role_info[role], show_alert=True)
    elif action == "guess":
        role_to_uid = {r: uid for uid, r in game["roles"].items()}
        if u.id != role_to_uid.get("Police"):
            await query.answer("🚨 Sirf POLICE hi Chor pakad sakta hai!", show_alert=True)
            return
        guessed_uid = int(parts[3])
        await query.answer("🎯 Guess locked!")
        await _cp_resolve_round(chat_id, context, guessed_uid=guessed_uid, msg=query.message)
    elif action == "next":
        if u.id not in game["players"]:
            await query.answer("Sirf players next round start kar sakte hain!", show_alert=True)
            return
        await query.answer("🔥 Next Round!")
        await _cp_start_round(chat_id, context, msg_edit=query.edit_message_text)


# ==============================================================================
#  5. TRUTH OR DARE (50 UNIQUE TRUTHS + 50 UNIQUE DARES) & SPIN THE BOTTLE
# ==============================================================================
def _td_card(user_id: int, user_name: str, mode: str, text: str, num: int) -> Tuple[str, InlineKeyboardMarkup]:
    header = "💬 <b>ᴛʀᴜᴛʜ ᴄʜᴀʟʟᴇɴɢᴇ</b>" if mode == "truth" else "🔥 <b>ᴅᴀʀᴇ ᴄʜᴀʟʟᴇɴɢᴇ</b>"
    total = len(TRUTHS) if mode == "truth" else len(DARES)
    body = (
        f"{header}  <code>(#{num}/{total})</code>\n"
        f"{LINE}\n"
        f"🎯 <b>ᴘʟᴀʏᴇʀ:</b> {mention_html(user_id, user_name)}\n\n"
        f"❝ <b>{html.escape(text)}</b> ❞\n\n"
        f"🪙 <i>Complete karo +50 Coins jeeto, ya Skip (-30 Coins)!</i>\n"
        f"{LINE}"
    )
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ ᴄᴏᴍᴘʟᴇᴛᴇᴅ (+50 🪙)", callback_data=f"td:done:{user_id}"),
            InlineKeyboardButton("⏭ sᴋɪᴘ (-30 🪙)", callback_data=f"td:skip:{user_id}"),
        ],
        [
            InlineKeyboardButton("💬 ɴᴇxᴛ ᴛʀᴜᴛʜ", callback_data="td:truth:0"),
            InlineKeyboardButton("🔥 ɴᴇxᴛ ᴅᴀʀᴇ", callback_data="td:dare:0"),
            InlineKeyboardButton("🎲 ʀᴀɴᴅᴏᴍ", callback_data="td:rand:0"),
        ],
    ])
    return body, kb


async def cmd_td(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    u = update.effective_user
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("💬 ᴛʀᴜᴛʜ (50)", callback_data="td:truth:0"),
            InlineKeyboardButton("🔥 ᴅᴀʀᴇ (50)", callback_data="td:dare:0"),
        ],
        [InlineKeyboardButton("🎲 sᴜʀᴘʀɪsᴇ ᴍᴇ (ʀᴀɴᴅᴏᴍ)", callback_data="td:rand:0")],
    ])
    await update.effective_message.reply_html(
        f"🔥 <b>ᴛʀᴜᴛʜ ᴏʀ ᴅᴀʀᴇ — ᴡɪᴢᴀʀᴅ ᴇᴅɪᴛɪᴏɴ</b>\n{LINE}\n"
        f"🎯 {mention_html(u.id, u.first_name)}, apni himmat dikhao!\n"
        f"<i>50 Unique Truths + 50 Unique Dares — zero repeats!</i>",
        reply_markup=kb,
    )


async def cmd_truth(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    u = update.effective_user
    q_txt, num = next_td_item(update.effective_chat.id, "truth")
    body, kb = _td_card(u.id, u.first_name, "truth", q_txt, num)
    await update.effective_message.reply_html(body, reply_markup=kb)


async def cmd_dare(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    u = update.effective_user
    q_txt, num = next_td_item(update.effective_chat.id, "dare")
    body, kb = _td_card(u.id, u.first_name, "dare", q_txt, num)
    await update.effective_message.reply_html(body, reply_markup=kb)


async def cb_td(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    _, action, target_str = query.data.split(":")
    target_id = int(target_str)
    u = query.from_user
    db.ensure_user(u.id, u.first_name, u.username or "")

    if action == "done":
        if target_id and u.id != target_id:
            await query.answer("Ye challenge kisi aur ka hai! Apna Next button dabao.", show_alert=True)
            return
        db.add_coins(u.id, 50)
        db.add_xp(u.id, 20)
        await query.answer("🔥 Shabash! +50 Coins & +20 XP mil gaye!", show_alert=True)
        kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("💬 ɴᴇxᴛ ᴛʀᴜᴛʜ", callback_data="td:truth:0"),
            InlineKeyboardButton("🔥 ɴᴇxᴛ ᴅᴀʀᴇ", callback_data="td:dare:0"),
            InlineKeyboardButton("🎲 ʀᴀɴᴅᴏᴍ", callback_data="td:rand:0"),
        ]])
        await query.edit_message_text(
            f"✅ <b>ᴄʜᴀʟʟᴇɴɢᴇ ᴄᴏᴍᴘʟᴇᴛᴇᴅ!</b>\n"
            f"🏆 {mention_html(u.id, u.first_name)} ne challenge pura kiya aur jeete <b>+50 🪙 &amp; +20 XP!</b>",
            parse_mode=ParseMode.HTML,
            reply_markup=kb,
        )
    elif action == "skip":
        if target_id and u.id != target_id:
            await query.answer("Sirf wahi player skip kar sakta hai!", show_alert=True)
            return
        db.add_coins(u.id, -30)
        await query.answer("🐔 Darr gaye! -30 Coins kat gaye!", show_alert=True)
        mode = random.choice(["truth", "dare"])
        q_txt, num = next_td_item(update.effective_chat.id, mode)
        body, kb = _td_card(u.id, u.first_name, mode, q_txt, num)
        await query.edit_message_text(body, parse_mode=ParseMode.HTML, reply_markup=kb)
    else:
        mode = random.choice(["truth", "dare"]) if action == "rand" else action
        q_txt, num = next_td_item(update.effective_chat.id, mode)
        body, kb = _td_card(u.id, u.first_name, mode, q_txt, num)
        await query.answer()
        await query.edit_message_text(body, parse_mode=ParseMode.HTML, reply_markup=kb)


async def cmd_spin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    rows = db.conn.execute(
        "SELECT user_id, first_name FROM group_members WHERE chat_id=? ORDER BY last_seen DESC LIMIT 30",
        (chat.id,),
    ).fetchall()
    if len(rows) < 2:
        await update.effective_message.reply_html("🍾 Kam se kam 2 active members chahiye! Group mein thoda chat karo pehle.")
        return
    msg = await update.effective_message.reply_html("🍾 <i>Bottle ghoom rahi hai...</i> 🌀")
    await asyncio.sleep(1.5)
    chosen = random.choice(rows)
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("💬 ɢɪᴠᴇ ᴛʀᴜᴛʜ", callback_data="td:truth:0"),
        InlineKeyboardButton("🔥 ɢɪᴠᴇ ᴅᴀʀᴇ", callback_data="td:dare:0"),
    ]])
    await msg.edit_text(
        f"🍾 <b>sᴘɪɴ ᴛʜᴇ ʙᴏᴛᴛʟᴇ!</b>\n{LINE}\n"
        f"👉 Bottle ruki hai: {mention_html(chosen['user_id'], chosen['first_name'])} par!\n"
        f"<i>Ab Truth ya Dare chuno!</i>",
        parse_mode=ParseMode.HTML,
        reply_markup=kb,
    )


# ==============================================================================
#  6. BONUS GAMES: TIC-TAC-TOE, RPS, WORD CHAIN, FUN SOCIAL
# ==============================================================================
def _ttt_kb(gid: str, board: List[str]) -> InlineKeyboardMarkup:
    rows = []
    for r in range(3):
        row = []
        for c in range(3):
            idx = r * 3 + c
            sym = board[idx] if board[idx] != " " else "⬜"
            row.append(InlineKeyboardButton(sym, callback_data=f"ttt:{gid}:{idx}"))
        rows.append(row)
    return InlineKeyboardMarkup(rows)


def _ttt_winner(b: List[str]) -> Optional[str]:
    wins = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
    for x, y, z in wins:
        if b[x] != " " and b[x] == b[y] == b[z]:
            return b[x]
    return "DRAW" if " " not in b else None


async def cmd_ttt(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    u = update.effective_user
    gid = secrets.token_hex(4)
    TTT_GAMES[gid] = {
        "p1": (u.id, u.first_name),
        "p2": None,
        "board": [" "] * 9,
        "turn": "X",
    }
    await update.effective_message.reply_html(
        f"❌⭕ <b>ᴛɪᴄ-ᴛᴀᴄ-ᴛᴏᴇ</b>\n{LINE}\n"
        f"❌ <b>Player 1:</b> {mention_html(u.id, u.first_name)}\n"
        f"⭕ <b>Player 2:</b> <i>Koi bhi board par tap karke join karo!</i>\n"
        f"🏆 Winner gets <b>+150 🪙 Coins</b>!",
        reply_markup=_ttt_kb(gid, TTT_GAMES[gid]["board"]),
    )


async def cb_ttt(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    _, gid, idx_s = query.data.split(":")
    idx = int(idx_s)
    game = TTT_GAMES.get(gid)
    if not game:
        await query.answer("Game khatam ho chuka hai!", show_alert=True)
        return
    u = query.from_user
    if game["turn"] == "X":
        if u.id != game["p1"][0]:
            await query.answer("Abhi Player 1 (❌) ki baari hai!", show_alert=True)
            return
    else:
        if game["p2"] is None:
            if u.id == game["p1"][0]:
                await query.answer("Kisi doosre player ko join karne do!", show_alert=True)
                return
            game["p2"] = (u.id, u.first_name)
        elif u.id != game["p2"][0]:
            await query.answer("Abhi Player 2 (⭕) ki baari hai!", show_alert=True)
            return

    if game["board"][idx] != " ":
        await query.answer("Ye box already bhara hai!", show_alert=True)
        return

    sym = "❌" if game["turn"] == "X" else "⭕"
    game["board"][idx] = sym
    res = _ttt_winner(game["board"])
    if res:
        TTT_GAMES.pop(gid, None)
        if res == "DRAW":
            status = "🤝 <b>MATCH DRAW!</b> Dono ko +30 🪙!"
            db.add_coins(game["p1"][0], 30)
            if game["p2"]:
                db.add_coins(game["p2"][0], 30)
        else:
            win_p = game["p1"] if res == "❌" else game["p2"]
            db.add_coins(win_p[0], 150)
            status = f"🏆 <b>WINNER:</b> {mention_html(win_p[0], win_p[1])} ({res}) → <b>+150 🪙!</b>"
        await query.answer("Game Over!")
        await query.edit_message_text(
            f"❌⭕ <b>ᴛɪᴄ-ᴛᴀᴄ-ᴛᴏᴇ ʀᴇsᴜʟᴛ</b>\n{LINE}\n{status}",
            parse_mode=ParseMode.HTML,
            reply_markup=_ttt_kb(gid, game["board"]),
        )
        return

    game["turn"] = "O" if game["turn"] == "X" else "X"
    next_p = game["p1"] if game["turn"] == "X" else game["p2"]
    next_txt = mention_html(next_p[0], next_p[1]) if next_p else "<i>Any Player (Tap to Join!)</i>"
    await query.answer()
    await query.edit_message_text(
        f"❌⭕ <b>ᴛɪᴄ-ᴛᴀᴄ-ᴛᴏᴇ</b>\n{LINE}\n"
        f"❌ {html.escape(game['p1'][1])} vs ⭕ {html.escape(game['p2'][1]) if game['p2'] else 'Waiting...'}\n"
        f"👉 <b>Turn:</b> {next_txt} ({'❌' if game['turn'] == 'X' else '⭕'})",
        parse_mode=ParseMode.HTML,
        reply_markup=_ttt_kb(gid, game["board"]),
    )


async def cmd_rps(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    bet = int(context.args[0]) if (context.args and context.args[0].isdigit()) else 0
    u = update.effective_user
    if bet > 0:
        row = db.ensure_user(u.id, u.first_name, u.username or "")
        if bet > row["coins"]:
            await update.effective_message.reply_html("❌ Itne coins nahi hain!")
            return
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("🪨 Rock", callback_data=f"rps:{u.id}:{bet}:rock"),
        InlineKeyboardButton("📄 Paper", callback_data=f"rps:{u.id}:{bet}:paper"),
        InlineKeyboardButton("✂️ Scissors", callback_data=f"rps:{u.id}:{bet}:scissors"),
    ]])
    await update.effective_message.reply_html(
        f"🪨📄✂️ <b>ʀᴏᴄᴋ ᴘᴀᴘᴇʀ sᴄɪssᴏʀs</b>\n"
        f"💰 Bet: <b>{bet} 🪙</b> — Apna move chuno!",
        reply_markup=kb,
    )


async def cb_rps(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    _, uid_s, bet_s, move = query.data.split(":")
    uid, bet = int(uid_s), int(bet_s)
    if query.from_user.id != uid:
        await query.answer("Ye tumhara match nahi hai!", show_alert=True)
        return
    bot_move = random.choice(["rock", "paper", "scissors"])
    icons = {"rock": "🪨", "paper": "📄", "scissors": "✂️"}
    wins = {("rock", "scissors"), ("paper", "rock"), ("scissors", "paper")}
    if move == bot_move:
        res = "🤝 <b>DRAW!</b> Coins safe hain."
    elif (move, bot_move) in wins:
        win_amt = bet if bet > 0 else 40
        db.add_coins(uid, win_amt)
        res = f"🏆 <b>TUM JEETE!</b> +{win_amt} 🪙 Coins!"
    else:
        if bet > 0:
            db.add_coins(uid, -bet)
        res = f"😈 <b>WIZARD BOT JEETA!</b>" + (f" -{bet} 🪙 Coins!" if bet else "")
    await query.answer()
    await query.edit_message_text(
        f"🪨📄✂️ <b>ʀᴘs ʀᴇsᴜʟᴛ</b>\n{LINE}\n"
        f"You: {icons[move]}  vs  Bot: {icons[bot_move]}\n{res}",
        parse_mode=ParseMode.HTML,
    )


async def cmd_wordchain(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if chat_id in WORDCHAIN_GAMES:
        WORDCHAIN_GAMES.pop(chat_id, None)
        await update.effective_message.reply_html("🛑 Word Chain game stopped!")
        return
    starters = ["wizard", "apple", "tiger", "rocket", "music", "dragon", "planet"]
    word = random.choice(starters)
    WORDCHAIN_GAMES[chat_id] = {"last": word, "used": {word}, "last_user": 0}
    await update.effective_message.reply_html(
        f"🔤 <b>ᴡᴏʀᴅ ᴄʜᴀɪɴ sᴛᴀʀᴛᴇᴅ!</b>\n{LINE}\n"
        f"Start word: <b>{word.upper()}</b>\n"
        f"👉 Agla word <b>'{word[-1].upper()}'</b> se start hona chahiye! (Har valid word par <b>+20 🪙</b>)\n"
        f"<i>Band karne ke liye dobara /wordchain likho.</i>"
    )


async def cmd_couple(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    rows = db.conn.execute(
        "SELECT user_id, first_name FROM group_members WHERE chat_id=? ORDER BY last_seen DESC LIMIT 40",
        (update.effective_chat.id,),
    ).fetchall()
    if len(rows) < 2:
        await update.effective_message.reply_html("💑 Kam se kam 2 active members chahiye!")
        return
    a, b = random.sample(rows, 2)
    pct = random.randint(65, 100)
    await update.effective_message.reply_html(
        f"💑 <b>ᴄᴏᴜᴘʟᴇ ᴏғ ᴛʜᴇ ᴅᴀʏ</b>\n{LINE}\n"
        f"❤️ {mention_html(a['user_id'], a['first_name'])}  +  {mention_html(b['user_id'], b['first_name'])}\n"
        f"💘 Match: <b>{pct}%</b> <code>[{progress_bar(pct)}]</code>\n"
        f"🎉 <i>Shaadi mein paneer pakka!</i>"
    )


async def cmd_ship(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    u = update.effective_user
    target = await _get_target_from_reply(update)
    if target:
        n1, n2 = u.first_name, target[1]
    elif len(context.args) >= 2:
        n1, n2 = context.args[0], context.args[1]
    else:
        await update.effective_message.reply_html("❤️ Kisi ko reply karo ya likho: <code>/ship Name1 Name2</code>")
        return
    pct = random.randint(1, 100)
    verdict = "💍 Made in Heaven!" if pct >= 80 else ("😍 Cute Jodi!" if pct >= 50 else "😂 Best Friends hi theek ho!")
    await update.effective_message.reply_html(
        f"💘 <b>ʟᴏᴠᴇ ᴍᴇᴛᴇʀ</b>\n{LINE}\n"
        f"❤️ <b>{html.escape(n1)}</b> × <b>{html.escape(n2)}</b>\n"
        f"📊 <b>{pct}%</b> <code>[{progress_bar(pct)}]</code>\n"
        f"💬 {verdict}"
    )


async def cmd_roast(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    target = await _get_target_from_reply(update)
    name = target[1] if target else (" ".join(context.args) if context.args else update.effective_user.first_name)
    await update.effective_message.reply_html(f"🔥 {html.escape(random.choice(ROASTS).format(name=name))}")


async def cmd_compliment(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    target = await _get_target_from_reply(update)
    name = target[1] if target else (" ".join(context.args) if context.args else update.effective_user.first_name)
    await update.effective_message.reply_html(f"✨ {html.escape(random.choice(COMPLIMENTS).format(name=name))}")


async def cmd_afk(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    u = update.effective_user
    reason = " ".join(context.args) if context.args else "Busy hoon!"
    db.ensure_user(u.id, u.first_name, u.username or "")
    db.conn.execute("UPDATE users SET afk_reason=?, afk_since=? WHERE user_id=?", (reason, time.time(), u.id))
    db.conn.commit()
    await update.effective_message.reply_html(
        f"💤 {mention_html(u.id, u.first_name)} is now <b>AFK</b>!\n📝 Reason: <i>{html.escape(reason)}</i>"
    )


# ==============================================================================
#  7. DAILY UTILITY & MEDIA TOOLKIT
# ==============================================================================
async def cmd_qr(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not HAS_QRCODE or not HAS_PIL:
        await update.effective_message.reply_html("⚠️ Install karo: <code>pip install qrcode pillow</code>")
        return
    if not context.args:
        await update.effective_message.reply_html("📱 Usage: <code>/qr https://t.me/yourlink</code>")
        return
    data = " ".join(context.args)
    img = qrcode.make(data)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    await update.effective_message.reply_photo(buf, caption=f"📱 <b>QR Generated!</b>", parse_mode=ParseMode.HTML)


async def cmd_tts(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not HAS_GTTS:
        await update.effective_message.reply_html("⚠️ Install karo: <code>pip install gTTS</code>")
        return
    text = " ".join(context.args)
    if not text and update.effective_message.reply_to_message:
        text = update.effective_message.reply_to_message.text or ""
    if not text:
        await update.effective_message.reply_html("🎙 Usage: <code>/tts Namaste dosto!</code>")
        return
    lang = "hi" if any("\u0900" <= c <= "\u097f" for c in text) else "en"

    def _make_tts() -> io.BytesIO:
        b = io.BytesIO()
        gTTS(text=text[:400], lang=lang).write_to_fp(b)
        b.seek(0)
        return b

    audio_buf = await asyncio.to_thread(_make_tts)
    await update.effective_message.reply_voice(audio_buf, caption=f"🎙 <b>TTS ({lang.upper()})</b>", parse_mode=ParseMode.HTML)


async def cmd_sticker(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not HAS_PIL:
        await update.effective_message.reply_html("⚠️ Install karo: <code>pip install pillow</code>")
        return
    rep = update.effective_message.reply_to_message
    if not rep or not rep.photo:
        await update.effective_message.reply_html("🖼 Kisi photo par reply karke <code>/sticker</code> likho!")
        return
    tg_file = await rep.photo[-1].get_file()
    raw = bytes(await tg_file.download_as_bytearray())

    def _conv() -> io.BytesIO:
        im = Image.open(io.BytesIO(raw)).convert("RGBA")
        im.thumbnail((512, 512))
        out = io.BytesIO()
        im.save(out, format="WEBP")
        out.seek(0)
        return out

    webp_buf = await asyncio.to_thread(_conv)
    await update.effective_message.reply_sticker(webp_buf)


async def cmd_toimg(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not HAS_PIL:
        await update.effective_message.reply_html("⚠️ Install karo: <code>pip install pillow</code>")
        return
    rep = update.effective_message.reply_to_message
    if not rep or not rep.sticker or rep.sticker.is_animated or rep.sticker.is_video:
        await update.effective_message.reply_html("🖼 Static sticker par reply karke <code>/toimg</code> likho!")
        return
    tg_file = await rep.sticker.get_file()
    raw = bytes(await tg_file.download_as_bytearray())

    def _conv() -> io.BytesIO:
        im = Image.open(io.BytesIO(raw)).convert("RGBA")
        out = io.BytesIO()
        im.save(out, format="PNG")
        out.seek(0)
        return out

    png_buf = await asyncio.to_thread(_conv)
    await update.effective_message.reply_photo(png_buf, caption=f"🖼 <b>Sticker → Image</b>", parse_mode=ParseMode.HTML)


async def cmd_meme(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not HAS_PIL:
        await update.effective_message.reply_html("⚠️ Install karo: <code>pip install pillow</code>")
        return
    rep = update.effective_message.reply_to_message
    if not rep or not rep.photo or not context.args:
        await update.effective_message.reply_html("😂 Photo par reply karo: <code>/meme Top Text | Bottom Text</code>")
        return
    raw_txt = " ".join(context.args)
    parts = [p.strip().upper() for p in raw_txt.split("|", 1)]
    top_t = parts[0]
    bot_t = parts[1] if len(parts) > 1 else ""
    tg_file = await rep.photo[-1].get_file()
    raw = bytes(await tg_file.download_as_bytearray())

    def _draw_meme() -> io.BytesIO:
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        draw = ImageDraw.Draw(im)
        w, h = im.size
        fsize = max(24, w // 12)
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", fsize)
        except OSError:
            font = ImageFont.load_default()

        def draw_centered(txt: str, y: int) -> None:
            if not txt:
                return
            bbox = draw.textbbox((0, 0), txt, font=font)
            tw = bbox[2] - bbox[0]
            x = max(10, (w - tw) // 2)
            for dx in (-2, -1, 0, 1, 2):
                for dy in (-2, -1, 0, 1, 2):
                    draw.text((x + dx, y + dy), txt, font=font, fill="black")
            draw.text((x, y), txt, font=font, fill="white")

        draw_centered(top_t, int(h * 0.04))
        draw_centered(bot_t, int(h * 0.84))
        out = io.BytesIO()
        im.save(out, format="JPEG", quality=92)
        out.seek(0)
        return out

    meme_buf = await asyncio.to_thread(_draw_meme)
    await update.effective_message.reply_photo(meme_buf, caption=f"😂 <b>Meme Ready!</b>", parse_mode=ParseMode.HTML)


async def cmd_img2pdf(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not HAS_PIL:
        await update.effective_message.reply_html("⚠️ Install karo: <code>pip install pillow</code>")
        return
    IMG2PDF_BUFFER[update.effective_user.id] = []
    await update.effective_message.reply_html(
        f"📄 <b>ɪᴍɢ2ᴘᴅғ ᴍᴏᴅᴇ sᴛᴀʀᴛᴇᴅ!</b>\nAb jitni bhi photos PDF mein dalni hain bhejo, aur finish hone par <code>/donepdf</code> likho!"
    )


async def cmd_donepdf(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    uid = update.effective_user.id
    imgs = IMG2PDF_BUFFER.pop(uid, [])
    if not imgs:
        await update.effective_message.reply_html("❌ Koi photo collect nahi hui! Pehle <code>/img2pdf</code> chalao.")
        return

    def _build() -> io.BytesIO:
        pil_imgs = [Image.open(io.BytesIO(b)).convert("RGB") for b in imgs]
        out = io.BytesIO()
        pil_imgs[0].save(out, format="PDF", save_all=True, append_images=pil_imgs[1:])
        out.seek(0)
        return out

    pdf_buf = await asyncio.to_thread(_build)
    await update.effective_message.reply_document(
        pdf_buf, filename="wizard_images.pdf", caption=f"📄 <b>{len(imgs)} Images → PDF</b>", parse_mode=ParseMode.HTML
    )


async def cmd_mergepdf(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not HAS_PYPDF:
        await update.effective_message.reply_html("⚠️ Install karo: <code>pip install pypdf</code>")
        return
    MERGEPDF_BUFFER[update.effective_user.id] = []
    await update.effective_message.reply_html(
        "📚 <b>ᴍᴇʀɢᴇ ᴘᴅғ ᴍᴏᴅᴇ sᴛᴀʀᴛᴇᴅ!</b>\nApni PDF files bhejo, fir <code>/donemerge</code> likho!"
    )


async def cmd_donemerge(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    uid = update.effective_user.id
    pdfs = MERGEPDF_BUFFER.pop(uid, [])
    if len(pdfs) < 2:
        await update.effective_message.reply_html("❌ Kam se kam 2 PDFs bhejo pehle!")
        return

    def _merge() -> io.BytesIO:
        writer = PdfWriter()
        for b in pdfs:
            writer.append(io.BytesIO(b))
        out = io.BytesIO()
        writer.write(out)
        out.seek(0)
        return out

    merged = await asyncio.to_thread(_merge)
    await update.effective_message.reply_document(
        merged, filename="wizard_merged.pdf", caption=f"📚 <b>{len(pdfs)} PDFs Merged!</b>", parse_mode=ParseMode.HTML
    )


async def cmd_wiki(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.effective_message.reply_html("📚 Usage: <code>/wiki Python programming</code>")
        return
    q = urllib.parse.quote("_".join(context.args))
    try:
        data = await asyncio.to_thread(http_get_json, f"https://en.wikipedia.org/api/rest_v1/page/summary/{q}")
        title = data.get("title", "Wikipedia")
        extract = data.get("extract", "No summary found.")[:900]
        url = data.get("content_urls", {}).get("desktop", {}).get("page", "")
        await update.effective_message.reply_html(
            f"📚 <b>{html.escape(title)}</b>\n{LINE}\n{html.escape(extract)}\n\n"
            f"🔗 <a href=\"{url}\">Read More</a>",
            disable_web_page_preview=True,
        )
    except Exception:
        await update.effective_message.reply_html("❌ Wikipedia par is topic ka summary nahi mila.")


async def cmd_weather(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.effective_message.reply_html("🌤 Usage: <code>/weather Gorakhpur</code>")
        return
    city = urllib.parse.quote(" ".join(context.args))
    try:
        data = await asyncio.to_thread(http_get_json, f"https://wttr.in/{city}?format=j1", 10)
        cur = data["current_condition"][0]
        temp = cur["temp_C"]
        feels = cur["FeelsLikeC"]
        hum = cur["humidity"]
        wind = cur["windspeedKmph"]
        desc = cur["weatherDesc"][0]["value"]
        await update.effective_message.reply_html(
            f"🌤 <b>ᴡᴇᴀᴛʜᴇʀ — {html.escape(' '.join(context.args).title())}</b>\n{LINE}\n"
            f"🌡 <b>Temp:</b> <code>{temp}°C</code> (Feels like <code>{feels}°C</code>)\n"
            f"☁️ <b>Condition:</b> {html.escape(desc)}\n"
            f"💧 <b>Humidity:</b> <code>{hum}%</code>  |  💨 <b>Wind:</b> <code>{wind} km/h</code>\n"
            f"{LINE}"
        )
    except Exception:
        await update.effective_message.reply_html("❌ Weather fetch nahi ho paya, city name check karo.")


async def cmd_calc(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.effective_message.reply_html("🧮 Usage: <code>/calc (25 * 4) + sqrt(144)</code>")
        return
    expr = " ".join(context.args)
    try:
        ans = safe_eval_math(expr)
        ans_str = str(int(ans)) if ans.is_integer() else f"{ans:.6g}"
        await update.effective_message.reply_html(f"🧮 <code>{html.escape(expr)}</code> = <b>{ans_str}</b>")
    except Exception:
        await update.effective_message.reply_html("❌ Invalid math expression!")


async def cmd_pass(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    length = int(context.args[0]) if (context.args and context.args[0].isdigit()) else 14
    length = max(6, min(48, length))
    chars = string.ascii_letters + string.digits + "!@#$%^&*"
    pwd = "".join(secrets.choice(chars) for _ in range(length))
    await update.effective_message.reply_html(f"🔐 <b>Strong Password ({length} chars):</b>\n<code>{html.escape(pwd)}</code>")


async def cmd_translate(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not HAS_TRANSLATOR:
        await update.effective_message.reply_html("⚠️ Install karo: <code>pip install deep-translator</code>")
        return
    if not context.args:
        await update.effective_message.reply_html("🌐 Usage: <code>/tr hi How are you?</code> ya reply karke <code>/tr en</code>")
        return
    target_lang = context.args[0].lower()
    text = " ".join(context.args[1:])
    if not text and update.effective_message.reply_to_message:
        text = update.effective_message.reply_to_message.text or ""
    if not text:
        await update.effective_message.reply_html("🌐 Translate karne ke liye text do!")
        return
    try:
        translated = await asyncio.to_thread(lambda: GoogleTranslator(source="auto", target=target_lang).translate(text))
        await update.effective_message.reply_html(
            f"🌐 <b>ᴛʀᴀɴsʟᴀᴛɪᴏɴ ({html.escape(target_lang.upper())})</b>\n{LINE}\n{html.escape(translated)}"
        )
    except Exception as e:
        await update.effective_message.reply_html(f"❌ Translate error: <code>{html.escape(str(e))}</code>")


async def cmd_remind(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if len(context.args) < 2:
        await update.effective_message.reply_html("⏰ Usage: <code>/remind 10m Paani peena hai</code>")
        return
    secs = parse_duration(context.args[0])
    if not secs or secs > 86400 * 7:
        await update.effective_message.reply_html("❌ Valid time do (jaise <code>30s</code>, <code>15m</code>, <code>2h</code>).")
        return
    note = " ".join(context.args[1:])
    u = update.effective_user
    chat_id = update.effective_chat.id
    await update.effective_message.reply_html(f"⏰ Reminder set! Main tumhe <b>{format_duration(secs)}</b> baad ping karunga.")

    async def _ping() -> None:
        await asyncio.sleep(secs)
        try:
            await context.bot.send_message(
                chat_id,
                f"🔔 <b>ʀᴇᴍɪɴᴅᴇʀ!</b> {mention_html(u.id, u.first_name)}\n📝 {html.escape(note)}",
                parse_mode=ParseMode.HTML,
            )
        except TelegramError:
            pass

    asyncio.create_task(_ping())


async def cmd_todo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    uid = update.effective_user.id
    if not context.args or context.args[0].lower() == "list":
        rows = db.conn.execute("SELECT id, task, done FROM todos WHERE user_id=? ORDER BY id DESC LIMIT 15", (uid,)).fetchall()
        if not rows:
            await update.effective_message.reply_html("📝 Tumhari To-Do list khaali hai! Add karo: <code>/todo add Physics revise</code>")
            return
        lines = [f"📝 <b>ʏᴏᴜʀ ᴛᴏ-ᴅᴏ ʟɪsᴛ</b>\n{LINE}"]
        for r in rows:
            mark = "✅" if r["done"] else "⬜"
            lines.append(f"{mark} <code>#{r['id']}</code> — {html.escape(r['task'])}")
        lines.append(f"{LINE}\n<i>Complete karne ke liye: /todo done &lt;id&gt;</i>")
        await update.effective_message.reply_html("\n".join(lines))
    elif context.args[0].lower() == "add" and len(context.args) > 1:
        task = " ".join(context.args[1:])
        db.conn.execute("INSERT INTO todos(user_id, task) VALUES(?,?)", (uid, task))
        db.conn.commit()
        await update.effective_message.reply_html(f"✅ Task added: <b>{html.escape(task)}</b>")
    elif context.args[0].lower() == "done" and len(context.args) > 1 and context.args[1].isdigit():
        tid = int(context.args[1])
        db.conn.execute("UPDATE todos SET done=1 WHERE id=? AND user_id=?", (tid, uid))
        db.conn.commit()
        await update.effective_message.reply_html(f"🎉 Task <code>#{tid}</code> marked done!")
    else:
        await update.effective_message.reply_html("Usage: <code>/todo add &lt;task&gt;</code> | <code>/todo list</code> | <code>/todo done &lt;id&gt;</code>")


async def cmd_note(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    uid = update.effective_user.id
    if not context.args or context.args[0].lower() == "list":
        rows = db.conn.execute("SELECT name FROM notes WHERE user_id=?", (uid,)).fetchall()
        if not rows:
            await update.effective_message.reply_html("📓 Koi note saved nahi hai! Save karo: <code>/note save exam 15 Feb</code>")
            return
        names = ", ".join(f"<code>{html.escape(r['name'])}</code>" for r in rows)
        await update.effective_message.reply_html(f"📓 <b>Your Notes:</b> {names}")
    elif context.args[0].lower() == "save" and len(context.args) >= 3:
        name = context.args[1].lower()
        content = " ".join(context.args[2:])
        db.conn.execute(
            "INSERT INTO notes(user_id, name, content) VALUES(?,?,?) ON CONFLICT(user_id,name) DO UPDATE SET content=?",
            (uid, name, content, content),
        )
        db.conn.commit()
        await update.effective_message.reply_html(f"💾 Note <code>{html.escape(name)}</code> saved!")
    elif context.args[0].lower() == "get" and len(context.args) >= 2:
        name = context.args[1].lower()
        row = db.conn.execute("SELECT content FROM notes WHERE user_id=? AND name=?", (uid, name)).fetchone()
        if not row:
            await update.effective_message.reply_html("❌ Note nahi mila!")
        else:
            await update.effective_message.reply_html(f"📓 <b>{html.escape(name)}</b>:\n{html.escape(row['content'])}")
    else:
        await update.effective_message.reply_html("Usage: <code>/note save &lt;name&gt; &lt;text&gt;</code> | <code>/note get &lt;name&gt;</code> | <code>/note list</code>")


# Inline Whisper Mode
async def on_inline_query(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    iq = update.inline_query
    q = (iq.query or "").strip()
    if not q or " " not in q:
        return
    target_tag, secret_msg = q.split(" ", 1)
    if not target_tag.startswith("@"):
        return
    wid = secrets.token_hex(5)
    WHISPERS[wid] = {
        "sender_id": iq.from_user.id,
        "target_uname": target_tag.lstrip("@").lower(),
        "text": secret_msg[:190],
    }
    res = [
        InlineQueryResultArticle(
            id=wid,
            title=f"🔒 Send Secret Whisper to {target_tag}",
            description=secret_msg[:60],
            input_message_content=InputTextMessageContent(
                f"🔒 <b>sᴇᴄʀᴇᴛ ᴡʜɪsᴘᴇʀ</b> for <b>{html.escape(target_tag)}</b>!\n<i>Sirf wahi tap karke padh sakta hai.</i>",
                parse_mode=ParseMode.HTML,
            ),
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("👁️ ʀᴇᴀᴅ ᴡʜɪsᴘᴇʀ", callback_data=f"whisper:{wid}")]]),
        )
    ]
    await iq.answer(res, cache_time=1)


async def cb_whisper(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    wid = query.data.split(":", 1)[1]
    w = WHISPERS.get(wid)
    if not w:
        await query.answer("Whisper expired!", show_alert=True)
        return
    u = query.from_user
    if u.id == w["sender_id"] or (u.username and u.username.lower() == w["target_uname"]):
        await query.answer(f"🔒 Whisper:\n{w['text']}", show_alert=True)
    else:
        await query.answer("⛔ Ye secret whisper tumhare liye nahi hai!", show_alert=True)


# ==============================================================================
#  8. ENGAGEMENT: CONFESSIONS, GIVEAWAYS, POMODORO & OWNER TOOLS
# ==============================================================================
async def cmd_confesslink(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    if chat.type == ChatType.PRIVATE:
        await update.effective_message.reply_html("ℹ️ Ye command group mein chalao!")
        return
    bot_me = await context.bot.get_me()
    url = f"https://t.me/{bot_me.username}?start=confess_{chat.id}"
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("💌 sᴇɴᴅ ᴀɴᴏɴʏᴍᴏᴜs ᴄᴏɴғᴇssɪᴏɴ", url=url)]])
    await update.effective_message.reply_html(
        f"💌 <b>ᴀɴᴏɴʏᴍᴏᴜs ᴄᴏɴғᴇssɪᴏɴ ʙᴏx</b>\n{LINE}\n"
        f"Dil ki baat bina naam bataye group mein post karni hai? Neeche button dabao!",
        reply_markup=kb,
    )


async def cmd_confess(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_chat.type != ChatType.PRIVATE:
        await update.effective_message.reply_html("🔒 Anonymous confession ke liye mujhe DM (private chat) mein <code>/confess &lt;group_id&gt; &lt;message&gt;</code> bhejo!")
        return
    if len(context.args) < 2:
        await update.effective_message.reply_html("Usage: <code>/confess -1001234567890 Mera secret message</code>")
        return
    try:
        target_chat_id = int(context.args[0])
    except ValueError:
        await update.effective_message.reply_html("❌ Invalid Group ID!")
        return
    text = " ".join(context.args[1:])
    g = db.conn.execute("SELECT * FROM groups WHERE chat_id=?", (target_chat_id,)).fetchone()
    if not g or not g["confess_on"]:
        await update.effective_message.reply_html("❌ Is group mein confessions enabled nahi hain (ya bot wahan nahi hai).")
        return
    cur = db.conn.execute(
        "INSERT INTO confessions(target_chat_id, sender_id, text) VALUES(?,?,?)",
        (target_chat_id, update.effective_user.id, text),
    )
    db.conn.commit()
    cid = cur.lastrowid
    # Send approval card to group admins (first available admin / creator)
    sent_to_admin = False
    try:
        admins = await context.bot.get_chat_administrators(target_chat_id)
        for adm in admins:
            if adm.user.is_bot:
                continue
            try:
                kb = InlineKeyboardMarkup([[
                    InlineKeyboardButton("✅ ᴀᴘᴘʀᴏᴠᴇ", callback_data=f"conf:ok:{cid}"),
                    InlineKeyboardButton("❌ ʀᴇᴊᴇᴄᴛ", callback_data=f"conf:no:{cid}"),
                ]])
                await context.bot.send_message(
                    adm.user.id,
                    f"💌 <b>ɴᴇᴡ ᴄᴏɴғᴇssɪᴏɴ #{cid}</b>\n🏛 Group: <code>{html.escape(g['title'])}</code>\n{LINE}\n"
                    f"❝ {html.escape(text)} ❞",
                    parse_mode=ParseMode.HTML,
                    reply_markup=kb,
                )
                sent_to_admin = True
                break
            except TelegramError:
                continue
    except TelegramError:
        pass

    if sent_to_admin:
        await update.effective_message.reply_html("✅ Tumhara confession admin approval ke liye bhej diya gaya hai! 🔒")
    else:
        # Direct post fallback if no admin has started bot in DM
        await context.bot.send_message(
            target_chat_id,
            f"💌 <b>ᴀɴᴏɴʏᴍᴏᴜs ᴄᴏɴғᴇssɪᴏɴ #{cid}</b>\n{LINE}\n"
            f"❝ <i>{html.escape(text)}</i> ❞",
            parse_mode=ParseMode.HTML,
        )
        await update.effective_message.reply_html("✅ Confession anonymously post ho gaya! 💌")


async def cb_confess(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    _, action, cid_s = query.data.split(":")
    cid = int(cid_s)
    row = db.conn.execute("SELECT * FROM confessions WHERE id=?", (cid,)).fetchone()
    if not row or row["status"] != "pending":
        await query.answer("Already processed!", show_alert=True)
        return
    if action == "ok":
        db.conn.execute("UPDATE confessions SET status='approved' WHERE id=?", (cid,))
        db.conn.commit()
        await context.bot.send_message(
            row["target_chat_id"],
            f"💌 <b>ᴀɴᴏɴʏᴍᴏᴜs ᴄᴏɴғᴇssɪᴏɴ #{cid}</b>\n{LINE}\n"
            f"❝ <i>{html.escape(row['text'])}</i> ❞",
            parse_mode=ParseMode.HTML,
        )
        await query.answer("Approved & Posted!")
        await query.edit_message_text(f"✅ Confession #{cid} approved & posted in group!")
    else:
        db.conn.execute("UPDATE confessions SET status='rejected' WHERE id=?", (cid,))
        db.conn.commit()
        await query.answer("Rejected!")
        await query.edit_message_text(f"❌ Confession #{cid} rejected.")


async def cmd_giveaway(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await is_chat_admin(update, context):
        await update.effective_message.reply_html("⛔ Sirf admins giveaway start kar sakte hain!")
        return
    if len(context.args) < 2:
        await update.effective_message.reply_html("🎉 Usage: <code>/giveaway 5m 1000 Wizard Coins</code>")
        return
    secs = parse_duration(context.args[0])
    if not secs or secs > 86400 * 3:
        await update.effective_message.reply_html("❌ Valid duration daalo (e.g., <code>2m</code>, <code>1h</code>).")
        return
    prize = " ".join(context.args[1:])
    gwid = secrets.token_hex(4)
    GIVEAWAYS[gwid] = {"prize": prize, "chat_id": update.effective_chat.id, "entries": {}}
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("🎉 ᴊᴏɪɴ ɢɪᴠᴇᴀᴡᴀʏ (0)", callback_data=f"gw:{gwid}")]])
    sent = await update.effective_message.reply_html(
        f"🎉 <b>ᴡɪᴢᴀʀᴅ ɢɪᴠᴇᴀᴡᴀʏ!</b>\n{LINE}\n"
        f"🎁 <b>ᴘʀɪᴢᴇ:</b> {html.escape(prize)}\n"
        f"⏳ <b>ᴇɴᴅs ɪɴ:</b> <code>{format_duration(secs)}</code>\n\n"
        f"👇 <i>Participate karne ke liye button dabao!</i>",
        reply_markup=kb,
    )

    async def _finish() -> None:
        await asyncio.sleep(secs)
        gw = GIVEAWAYS.pop(gwid, None)
        if not gw:
            return
        if not gw["entries"]:
            res = "😢 Kisi ne join nahi kiya — Giveaway cancelled!"
        else:
            wid, wname = random.choice(list(gw["entries"].items()))
            res = (
                f"🏆 <b>ᴡɪɴɴᴇʀ:</b> {mention_html(wid, wname)}!\n"
                f"🎁 <b>ᴘʀɪᴢᴇ:</b> {html.escape(gw['prize'])}\n"
                f"👥 Total Entries: <code>{len(gw['entries'])}</code>"
            )
        try:
            await sent.edit_text(
                f"🏁 <b>ɢɪᴠᴇᴀᴡᴀʏ ᴇɴᴅᴇᴅ!</b>\n{LINE}\n{res}",
                parse_mode=ParseMode.HTML,
            )
        except TelegramError:
            pass

    asyncio.create_task(_finish())


async def cb_giveaway(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    gwid = query.data.split(":", 1)[1]
    gw = GIVEAWAYS.get(gwid)
    if not gw:
        await query.answer("Giveaway khatam ho chuka hai!", show_alert=True)
        return
    u = query.from_user
    if u.id in gw["entries"]:
        await query.answer("✅ Tum pehle se entered ho!", show_alert=True)
        return
    gw["entries"][u.id] = u.first_name
    await query.answer("🎉 Entry confirmed! Good luck!")
    try:
        await query.edit_message_reply_markup(
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton(f"🎉 ᴊᴏɪɴ ɢɪᴠᴇᴀᴡᴀʏ ({len(gw['entries'])})", callback_data=f"gw:{gwid}")]])
        )
    except BadRequest:
        pass


async def cmd_pomodoro(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    mins = int(context.args[0]) if (context.args and context.args[0].isdigit()) else 25
    mins = max(1, min(120, mins))
    u = update.effective_user
    chat_id = update.effective_chat.id
    await update.effective_message.reply_html(
        f"🍅 <b>ᴘᴏᴍᴏᴅᴏʀᴏ sᴛᴀʀᴛᴇᴅ ({mins} mins)</b>\n"
        f"🎯 {mention_html(u.id, u.first_name)}, phone side rakho aur focus karo!"
    )

    async def _pomo() -> None:
        await asyncio.sleep(mins * 60)
        db.add_xp(u.id, 40, 100)
        try:
            await context.bot.send_message(
                chat_id,
                f"🎉 <b>ᴘᴏᴍᴏᴅᴏʀᴏ ᴄᴏᴍᴘʟᴇᴛᴇ!</b> {mention_html(u.id, u.first_name)}\n"
                f"☕ 5-min break lo! Reward: <b>+40 XP &amp; +100 🪙</b>",
                parse_mode=ParseMode.HTML,
            )
        except TelegramError:
            pass

    asyncio.create_task(_pomo())


async def cmd_stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if OWNER_ID and update.effective_user.id != OWNER_ID:
        return
    ucnt = db.conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    gcnt = db.conn.execute("SELECT COUNT(*) FROM groups").fetchone()[0]
    await update.effective_message.reply_html(
        f"📊 <b>ᴡɪᴢᴀʀᴅ ʙᴏᴛ sᴛᴀᴛs</b>\n{LINE}\n"
        f"👤 Users: <code>{ucnt}</code>\n🏛 Groups: <code>{gcnt}</code>\n"
        f"🎮 Active Chor-Police: <code>{len(CHOR_POLICE_GAMES)}</code>"
    )


async def cmd_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not OWNER_ID or update.effective_user.id != OWNER_ID:
        await update.effective_message.reply_html("⛔ Owner only! Apna OWNER_ID code mein set karo.")
        return
    if not context.args:
        await update.effective_message.reply_html("Usage: <code>/broadcast Hello everyone!</code>")
        return
    msg = " ".join(context.args)
    rows = db.conn.execute("SELECT user_id FROM users").fetchall()
    ok = 0
    for r in rows:
        try:
            await context.bot.send_message(r["user_id"], f"📢 <b>ʙʀᴏᴀᴅᴄᴀsᴛ</b>\n{LINE}\n{html.escape(msg)}", parse_mode=ParseMode.HTML)
            ok += 1
        except TelegramError:
            pass
    await update.effective_message.reply_html(f"✅ Broadcast sent to <b>{ok}/{len(rows)}</b> users!")


# ==============================================================================
#  9. GLOBAL MESSAGE GUARDIAN (ANTI-SPAM, ANTI-LINK, NIGHTMODE, XP, AFK, FILTERS)
# ==============================================================================
LINK_RE = re.compile(r"(https?://|t\.me/|www\.)", re.IGNORECASE)


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    user = update.effective_user
    chat = update.effective_chat
    if not msg or not user or user.is_bot:
        return

    # 1. Media collectors (/img2pdf & /mergepdf)
    if user.id in IMG2PDF_BUFFER and msg.photo:
        f = await msg.photo[-1].get_file()
        IMG2PDF_BUFFER[user.id].append(bytes(await f.download_as_bytearray()))
        await msg.reply_html(f"📸 Photo #{len(IMG2PDF_BUFFER[user.id])} added! Finish ke liye <code>/donepdf</code> likho.")
        return
    if user.id in MERGEPDF_BUFFER and msg.document and (msg.document.file_name or "").lower().endswith(".pdf"):
        f = await msg.document.get_file()
        MERGEPDF_BUFFER[user.id].append(bytes(await f.download_as_bytearray()))
        await msg.reply_html(f"📄 PDF #{len(MERGEPDF_BUFFER[user.id])} added! Finish ke liye <code>/donemerge</code> likho.")
        return

    row = db.ensure_user(user.id, user.first_name, user.username or "")

    # 2. Clear AFK if user speaks
    if row["afk_reason"]:
        dur = format_duration(int(time.time() - row["afk_since"]))
        db.conn.execute("UPDATE users SET afk_reason='', afk_since=0 WHERE user_id=?", (user.id,))
        db.conn.commit()
        await msg.reply_html(f"👋 Welcome back {mention_html(user.id, user.first_name)}! (AFK for {dur})")

    # Check if replying to an AFK user
    if msg.reply_to_message and msg.reply_to_message.from_user:
        r_user = db.get_user(msg.reply_to_message.from_user.id)
        if r_user and r_user["afk_reason"]:
            await msg.reply_html(
                f"💤 <b>{html.escape(r_user['first_name'])}</b> abhi AFK hain!\n📝 Reason: <i>{html.escape(r_user['afk_reason'])}</i>"
            )

    text = msg.text or msg.caption or ""

    # 3. Group Moderation Checks
    if chat.type in (ChatType.GROUP, ChatType.SUPERGROUP):
        db.touch_member(chat.id, user.id, user.first_name, user.username or "")
        g = db.ensure_group(chat.id, chat.title or "")
        admin = await is_chat_admin(update, context, user.id)

        if not admin:
            # Night Mode
            if g["nightmode_on"] and (msg.photo or msg.video or msg.sticker or msg.animation or LINK_RE.search(text)):
                try:
                    await msg.delete()
                except TelegramError:
                    pass
                return

            # Anti-Link
            if g["antilink_on"] and LINK_RE.search(text):
                try:
                    await msg.delete()
                except TelegramError:
                    pass
                return

            # Bad-Word Filter
            if g["badwords_on"] and text:
                words = set(re.findall(r"[a-zA-Z]+", text.lower()))
                if words & BAD_WORDS:
                    try:
                        await msg.delete()
                    except TelegramError:
                        pass
                    return

            # Anti-Spam (6 msgs in 5s)
            if g["antispam_on"]:
                dq = SPAM_TRACKER[(chat.id, user.id)]
                now = time.time()
                dq.append(now)
                if len(dq) >= 6 and (now - dq[0]) < 5.0:
                    dq.clear()
                    try:
                        await msg.delete()
                    except TelegramError:
                        pass
                    return

        # 4. Word Chain Check
        wc = WORDCHAIN_GAMES.get(chat.id)
        if wc and text and re.fullmatch(r"[a-zA-Z]{2,25}", text.strip()):
            w = text.strip().lower()
            req_char = wc["last"][-1]
            if w[0] == req_char and w not in wc["used"] and user.id != wc["last_user"]:
                wc["last"] = w
                wc["used"].add(w)
                wc["last_user"] = user.id
                db.add_coins(user.id, 20)
                await msg.reply_html(f"✅ <b>{w.upper()}</b> (+20 🪙)! Next letter: <b>'{w[-1].upper()}'</b>")

        # 5. Custom Filters Check
        if text:
            lower_t = text.lower()
            f_rows = db.conn.execute("SELECT trigger, reply FROM filters WHERE chat_id=?", (chat.id,)).fetchall()
            for fr in f_rows:
                if fr["trigger"] in lower_t:
                    await msg.reply_html(html.escape(fr["reply"]))
                    break

    # 6. Passive XP & Level-Up (15s cooldown)
    now = time.time()
    if now - XP_COOLDOWN.get(user.id, 0) >= 15:
        XP_COOLDOWN[user.id] = now
        leveled_up, new_lvl = db.add_xp(user.id, random.randint(6, 14), random.randint(2, 6))
        if leveled_up and chat.type in (ChatType.GROUP, ChatType.SUPERGROUP):
            await msg.reply_html(
                f"🎊 <b>ʟᴇᴠᴇʟ ᴜᴘ!</b> {mention_html(user.id, user.first_name)} ab <b>Level {new_lvl}</b> par pahunch gaya! ⚡"
            )


# ==============================================================================
#  10. FASTEST VC MUSIC & VIDEO BOT ENGINE
#      (COVER ART + LIVE TIMER + BASS + VOLUME + AUTOPLAY + 3-TIER BYPASS)
# ==============================================================================
ASSISTANT_CLIENT: Any = None
VC_CALLS: Any = None
VC_READY: bool = False
VC_STATUS_REASON: str = "Not initialized yet"
BOT_USERNAME: str = ""

MUSIC_STATE: Dict[int, Dict[str, Any]] = {}


def _get_music_state(chat_id: int) -> Dict[str, Any]:
    if chat_id not in MUSIC_STATE:
        MUSIC_STATE[chat_id] = {
            "current": None,
            "queue": deque(),
            "loop": False,
            "paused": False,
            "autoplay": True,
            "bass": False,
            "volume": 100,
            "started_at": 0.0,
            "msg": None,
            "is_photo": False,
            "timer_task": None,
            "history": [],
        }
    return MUSIC_STATE[chat_id]


def _fmt_sec(sec: int) -> str:
    sec = max(0, sec)
    m, s = divmod(sec, 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def _timer_btn_label(chat_id: int) -> str:
    st = _get_music_state(chat_id)
    cur = st["current"]
    if not cur:
        return "00:00 ────────── 00:00"
    dur_sec = cur.get("dur_sec", 0)
    elapsed = int(time.time() - st["started_at"]) if st["started_at"] else 0
    if dur_sec > 0:
        elapsed = min(elapsed, dur_sec)
        pos = max(0, min(9, int((elapsed / dur_sec) * 10)))
        bar = "─" * pos + "●" + "─" * (9 - pos)
        return f"{_fmt_sec(elapsed)} {bar} {_fmt_sec(dur_sec)}"
    return f"{_fmt_sec(elapsed)} ────●──── LIVE"


def _np_template(chat_id: int) -> str:
    st = _get_music_state(chat_id)
    cur = st["current"]
    if not cur:
        return f"⏹ <b>𝐍𝐨 𝐓𝐫𝐚𝐜𝐤 𝐏𝐥𝐚𝐲𝐢𝐧𝐠</b>  •  <b>{BRAND}</b>"

    singer_txt = html.escape(cur.get("singer") or "Unknown Artist")
    mode_tag = "🎬 𝐕𝐢𝐝𝐞𝐨" if cur.get("video") else "🎧 𝐀𝐮𝐝𝐢𝐨"
    status_tag = "⏸ 𝐏𝐚𝐮𝐬𝐞𝐝" if st["paused"] else "▶️ 𝐏𝐥𝐚𝐲𝐢𝐧𝐠"
    req_display = mention_html(cur["req_id"], cur["req_name"])

    return (
        f"🎵 <b>𝐍𝐨𝐰 𝐏𝐥𝐚𝐲𝐢𝐧𝐠</b>  •  <b>{BRAND}</b>\n\n"
        f"<blockquote><b>{html.escape(cur['title'])}</b>\n"
        f"🎤 {singer_txt}</blockquote>\n\n"
        f"⏱ <b>𝐃𝐮𝐫𝐚𝐭𝐢𝐨𝐧 :</b> <code>{cur.get('duration', 'LIVE')}</code>\n"
        f"🎧 <b>𝐏𝐥𝐚𝐲𝐞𝐝 𝐁𝐲 :</b> {req_display}\n"
        f"🎛 <b>𝐌𝐨𝐝𝐞 :</b> {mode_tag}  •  {status_tag}  •  🔊 <code>{st['volume']}%</code>"
    )


def _music_controls_kb(chat_id: int) -> InlineKeyboardMarkup:
    st = _get_music_state(chat_id)
    auto_lbl = "📻 𝐀𝐮𝐭𝐨𝐏𝐥𝐚𝐲: 𝐎𝐍" if st["autoplay"] else "📻 𝐀𝐮𝐭𝐨𝐏𝐥𝐚𝐲: 𝐎𝐅𝐅"
    rows = [
        [
            InlineKeyboardButton(_timer_btn_label(chat_id), callback_data=f"mus:noop:{chat_id}"),
        ],
        [
            InlineKeyboardButton("⏸", callback_data=f"mus:pause:{chat_id}"),
            InlineKeyboardButton("🔁", callback_data=f"mus:loop:{chat_id}"),
            InlineKeyboardButton("▶️", callback_data=f"mus:resume:{chat_id}"),
            InlineKeyboardButton("⏭", callback_data=f"mus:skip:{chat_id}"),
            InlineKeyboardButton("⏹", callback_data=f"mus:stop:{chat_id}"),
        ],
        [
            InlineKeyboardButton("🔉 -20%", callback_data=f"mus:vdown:{chat_id}"),
            InlineKeyboardButton("🔊 +20%", callback_data=f"mus:vup:{chat_id}"),
        ],
        [
            InlineKeyboardButton(auto_lbl, callback_data=f"mus:auto:{chat_id}"),
            *(
                [InlineKeyboardButton("➕ 𝐀𝐝𝐝 𝐌𝐞", url=f"https://t.me/{BOT_USERNAME}?startgroup=true")]
                if BOT_USERNAME
                else []
            ),
        ],
        [
            InlineKeyboardButton("🗑 𝐂𝐥𝐨𝐬𝐞", callback_data=f"mus:close:{chat_id}"),
        ],
    ]
    return InlineKeyboardMarkup(rows)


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


def _jiosaavn_search_sync(query: str, skip_titles: Optional[Set[str]] = None) -> Optional[Dict[str, Any]]:
    """Fast cookie-free JioSaavn search (320kbps audio + 500x500 cover art) — never blocked on cloud IPs."""
    q = urllib.parse.quote(query)
    endpoints = [
        f"https://saavn.sumit.co/api/search/songs?query={q}&limit=5",
        f"https://saavn.dev/api/search/songs?query={q}&limit=5",
        f"https://jiosaavn-api-privatecvc2.vercel.app/search/songs?query={q}",
    ]
    skip_lower = {s.lower() for s in (skip_titles or set())}
    for ep in endpoints:
        try:
            data = http_get_json(ep, timeout=7)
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
                    "title": title[:70],
                    "singer": html.unescape(str(singer))[:50],
                    "url": stream_url,
                    "thumb": thumb,
                    "webpage": item.get("url") or "",
                    "dur_sec": dur,
                    "duration": _fmt_sec(dur) if dur else "LIVE",
                    "video": False,
                }
        except Exception:
            continue
    return None


def _extract_yt_id(text: str) -> Optional[str]:
    m = re.search(r"(?:v=|youtu\.be/|shorts/|embed/)([A-Za-z0-9_-]{11})", text)
    return m.group(1) if m else None


def _piped_invidious_sync(video_id: str, video: bool = False) -> Optional[Dict[str, Any]]:
    """Zero-cookie YouTube Audio/Video fallback via public Piped & Invidious instances."""
    piped_hosts = [
        "https://pipedapi.kavin.rocks",
        "https://pipedapi.adminforge.de",
        "https://api.piped.private.coffee",
    ]
    for host in piped_hosts:
        try:
            data = http_get_json(f"{host}/streams/{video_id}", timeout=7)
            title = (data.get("title") or "YouTube Track")[:70]
            singer = (data.get("uploader") or "YouTube")[:50]
            thumb = data.get("thumbnailUrl") or f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"
            dur = int(data.get("duration") or 0)
            stream_url = ""
            if video:
                vstreams = [s for s in (data.get("videoStreams") or []) if not s.get("videoOnly") and s.get("url")]
                if vstreams:
                    vstreams.sort(key=lambda s: int(re.sub(r"\D", "", str(s.get("quality", "0"))) or 0))
                    # Pick up to 720p
                    under_720 = [s for s in vstreams if (int(re.sub(r"\D", "", str(s.get("quality", "0"))) or 0) <= 720)]
                    stream_url = (under_720[-1] if under_720 else vstreams[0])["url"]
            else:
                astreams = [s for s in (data.get("audioStreams") or []) if s.get("url")]
                if astreams:
                    astreams.sort(key=lambda s: int(s.get("bitrate") or 0))
                    stream_url = astreams[-1]["url"]
            if stream_url:
                return {
                    "title": title,
                    "singer": singer,
                    "url": stream_url,
                    "thumb": thumb,
                    "webpage": f"https://youtu.be/{video_id}",
                    "dur_sec": dur,
                    "duration": _fmt_sec(dur) if dur else "LIVE",
                    "video": video,
                }
        except Exception:
            continue

    inv_hosts = [
        "https://inv.nadeko.net",
        "https://yewtu.be",
        "https://invidious.nerdvpn.de",
    ]
    for host in inv_hosts:
        try:
            data = http_get_json(f"{host}/api/v1/videos/{video_id}", timeout=7)
            title = (data.get("title") or "YouTube Track")[:70]
            singer = (data.get("author") or "YouTube")[:50]
            thumb = f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"
            dur = int(data.get("lengthSeconds") or 0)
            stream_url = ""
            if video:
                fmts = [f for f in (data.get("formatStreams") or []) if f.get("url")]
                if fmts:
                    stream_url = fmts[-1]["url"]
            else:
                afmts = [f for f in (data.get("adaptiveFormats") or []) if "audio" in str(f.get("type", "")) and f.get("url")]
                if afmts:
                    stream_url = afmts[-1]["url"]
                else:
                    fmts = [f for f in (data.get("formatStreams") or []) if f.get("url")]
                    if fmts:
                        stream_url = fmts[-1]["url"]
            if stream_url:
                return {
                    "title": title,
                    "singer": singer,
                    "url": stream_url,
                    "thumb": thumb,
                    "webpage": f"https://youtu.be/{video_id}",
                    "dur_sec": dur,
                    "duration": _fmt_sec(dur) if dur else "LIVE",
                    "video": video,
                }
        except Exception:
            continue
    return None


def _pick_playable_url(info: Dict[str, Any], video: bool) -> Optional[str]:
    direct = info.get("url")
    if direct and "mhtml" not in str(info.get("ext", "")):
        return direct
    fmts = [
        f for f in (info.get("formats") or [])
        if f.get("url") and f.get("ext") != "mhtml" and f.get("protocol") != "mhtml"
    ]
    if not fmts:
        return None
    if video:
        both = [f for f in fmts if f.get("vcodec") != "none" and f.get("acodec") != "none"]
        if both:
            under_720 = [f for f in both if (f.get("height") or 0) <= 720]
            return (under_720[-1] if under_720 else both[-1])["url"]
        v_only = [f for f in fmts if f.get("vcodec") != "none"]
        if v_only:
            return v_only[-1]["url"]
    else:
        a_only = [f for f in fmts if f.get("acodec") != "none" and f.get("vcodec") == "none"]
        if a_only:
            return a_only[-1]["url"]
        has_a = [f for f in fmts if f.get("acodec") != "none"]
        if has_a:
            return has_a[-1]["url"]
    return fmts[-1]["url"]


def _extract_stream_sync(query: str, video: bool = False) -> Dict[str, Any]:
    """Bulletproof extractor: YouTube (yt-dlp unblocked format picker) -> Piped/Invidious -> JioSaavn -> SoundCloud."""
    cookie_path = _get_cookiefile()
    found_yt_id = _extract_yt_id(query)

    # First, if query is text (not URL), resolve exact YouTube video ID fast via flat search (never fails format check!)
    if not found_yt_id and not query.startswith(("http://", "https://")):
        try:
            with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "extract_flat": True, "default_search": "ytsearch1"}) as ydl:
                flat = ydl.extract_info(query, download=False)
                if "entries" in flat and flat["entries"]:
                    found_yt_id = flat["entries"][0].get("id")
        except Exception:
            pass

    target_q = f"https://www.youtube.com/watch?v={found_yt_id}" if found_yt_id else query

    # Note: Passing ignore_no_formats_error / omitting strict format prevents "Requested format is not available"!
    client_sets = (
        [["web_safari", "web_embedded"], ["default", "web_embedded"], ["tv", "mweb"]]
        if cookie_path
        else [["tv_embedded", "ios"], ["android_vr", "web_safari"], ["mweb", "android"]]
    )

    last_err: Optional[Exception] = None
    for clients in client_sets:
        ydl_opts: Dict[str, Any] = {
            "quiet": True,
            "no_warnings": True,
            "noplaylist": True,
            "default_search": "ytsearch1",
            "source_address": "0.0.0.0",
            "geo_bypass": True,
            "nocheckcertificate": True,
            "ignore_no_formats_error": True,
            "extractor_args": {"youtube": {"player_client": clients}},
        }
        if cookie_path:
            ydl_opts["cookiefile"] = cookie_path
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(target_q, download=False)
                if "entries" in info:
                    entries = [e for e in info["entries"] if e]
                    if not entries:
                        continue
                    info = entries[0]
                if not found_yt_id and info.get("id"):
                    found_yt_id = info.get("id")
                stream_url = _pick_playable_url(info, video)
                if stream_url:
                    dur = int(info.get("duration") or 0)
                    singer = info.get("artist") or info.get("creator") or info.get("uploader") or info.get("channel") or "YouTube"
                    return {
                        "title": (info.get("title") or "Unknown Track")[:70],
                        "singer": str(singer)[:50],
                        "url": stream_url,
                        "thumb": info.get("thumbnail") or (f"https://i.ytimg.com/vi/{found_yt_id}/hqdefault.jpg" if found_yt_id else ""),
                        "webpage": info.get("webpage_url") or target_q,
                        "dur_sec": dur,
                        "duration": _fmt_sec(dur) if dur else "LIVE",
                        "video": video,
                    }
        except Exception as e:
            last_err = e

    # Tier 2: Piped / Invidious for exact YouTube Video/Audio (Zero cookies needed!)
    if found_yt_id:
        pi_res = _piped_invidious_sync(found_yt_id, video=video)
        if pi_res:
            return pi_res

    # Tier 3: JioSaavn (Audio fallback)
    if not video and not query.startswith(("http://", "https://")):
        saavn = _jiosaavn_search_sync(query)
        if saavn:
            return saavn

    # Tier 4: SoundCloud (Audio fallback)
    if not video and not query.startswith(("http://", "https://")):
        try:
            with yt_dlp.YoutubeDL({"format": "bestaudio/best", "quiet": True, "no_warnings": True, "noplaylist": True}) as ydl:
                info = ydl.extract_info(f"scsearch1:{query}", download=False)
                if "entries" in info and info["entries"]:
                    info = info["entries"][0]
                sc_url = _pick_playable_url(info, False)
                if sc_url:
                    dur = int(info.get("duration") or 0)
                    singer = info.get("uploader") or info.get("artist") or "SoundCloud"
                    return {
                        "title": (info.get("title") or "Unknown Track")[:70],
                        "singer": str(singer)[:50],
                        "url": sc_url,
                        "thumb": info.get("thumbnail") or "",
                        "webpage": info.get("webpage_url") or "",
                        "dur_sec": dur,
                        "duration": _fmt_sec(dur) if dur else "LIVE",
                        "video": False,
                    }
        except Exception as e:
            last_err = e

    raise last_err or ValueError("Could not extract stream")


def _extract_autoplay_sync(last_title: str, history: List[str], video: bool = False) -> Optional[Dict[str, Any]]:
    """Fetch a fresh related song for Auto-Play (YouTube -> JioSaavn -> SoundCloud)."""
    clean_q = re.sub(r"\(.*?\)|\[.*?\]", "", last_title).strip()
    hist_set = set(history[-15:])
    cookie_path = _get_cookiefile()

    # Try YouTube related
    ydl_opts: Dict[str, Any] = {
        "format": "best[height<=720][vcodec!=none][acodec!=none]/best[vcodec!=none][acodec!=none]/best" if video else "bestaudio/best",
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "source_address": "0.0.0.0",
        "geo_bypass": True,
        "nocheckcertificate": True,
        "extractor_args": {"youtube": {"player_client": ["tv_embedded", "ios"]}},
    }
    if cookie_path:
        ydl_opts["cookiefile"] = cookie_path
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch5:{clean_q} song", download=False)
            entries = [e for e in (info.get("entries") or []) if e and e.get("url")]
            hist_lower = {h.lower() for h in hist_set}
            for e in entries:
                t = (e.get("title") or "").strip()
                if t and t.lower() not in hist_lower:
                    dur = int(e.get("duration") or 0)
                    singer = e.get("artist") or e.get("uploader") or e.get("channel") or "YouTube"
                    return {
                        "title": t[:70],
                        "singer": str(singer)[:50],
                        "url": e["url"],
                        "thumb": e.get("thumbnail") or "",
                        "webpage": e.get("webpage_url") or "",
                        "dur_sec": dur,
                        "duration": _fmt_sec(dur) if dur else "LIVE",
                        "video": video,
                    }
    except Exception:
        pass

    # Fallback JioSaavn for Auto-Play
    if not video:
        saavn = _jiosaavn_search_sync(f"{clean_q} hindi", skip_titles=hist_set)
        if saavn:
            return saavn
    return None


async def _ensure_assistant_in_chat(chat: Any, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not ASSISTANT_CLIENT:
        return
    try:
        await ASSISTANT_CLIENT.get_chat(chat.id)
        return
    except Exception:
        pass
    try:
        target = f"@{chat.username}" if getattr(chat, "username", None) else await context.bot.export_chat_invite_link(chat.id)
        try:
            await ASSISTANT_CLIENT.join_chat(target)
        except UserAlreadyParticipant:
            pass
    except Exception as e:
        logger.warning("Assistant auto-join skipped/failed for %s: %s", chat.id, e)


async def _start_vc_stream(chat_id: int, track: Dict[str, Any]) -> None:
    st = _get_music_state(chat_id)
    if PYTGCALLS_V2:
        kwargs: Dict[str, Any] = {"audio_parameters": AudioQuality.HIGH}
        if track["video"]:
            kwargs["video_parameters"] = VideoQuality.HD_720p
        stream = MediaStream(track["url"], **kwargs)
        await VC_CALLS.play(chat_id, stream)
    else:
        if track["video"]:
            stream = AudioVideoPiped(track["url"], HighQualityAudio(), MediumQualityVideo())
        else:
            stream = AudioPiped(track["url"], HighQualityAudio())
        try:
            await VC_CALLS.change_stream(chat_id, stream)
        except Exception:
            await VC_CALLS.join_group_call(chat_id, stream)
    try:
        await VC_CALLS.change_volume_call(chat_id, st["volume"])
    except Exception:
        pass


def _make_wide_cover_sync(thumb_url: str) -> Optional[io.BytesIO]:
    """Convert any square/portrait cover art into a sleek 16:9 wide banner so the Telegram card is full-width."""
    if not HAS_PIL or not thumb_url:
        return None
    try:
        req = urllib.request.Request(thumb_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as r:
            raw = r.read()
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        tw, th = 960, 540
        # Blurred dark background + centered crisp square cover
        bg = im.resize((tw, th)).point(lambda p: int(p * 0.35))
        fg_h = th - 36
        fg = im.resize((fg_h, fg_h)) if im.width == im.height else im.copy()
        if fg.height > fg_h:
            fg.thumbnail((tw - 40, fg_h))
        bg.paste(fg, ((tw - fg.width) // 2, (th - fg.height) // 2))
        out = io.BytesIO()
        bg.save(out, format="JPEG", quality=90)
        out.seek(0)
        return out
    except Exception:
        return None


async def _send_np_card(bot, chat_id: int, track: Dict[str, Any], prefix: str = "") -> Tuple[Any, bool]:
    caption = prefix + _np_template(chat_id)
    kb = _music_controls_kb(chat_id)
    thumb = track.get("thumb") or ""
    if thumb:
        try:
            wide_buf = await asyncio.to_thread(_make_wide_cover_sync, thumb)
            photo_arg = wide_buf if wide_buf else thumb
            sent = await bot.send_photo(
                chat_id, photo=photo_arg, caption=caption, parse_mode=ParseMode.HTML, reply_markup=kb
            )
            return sent, True
        except Exception:
            pass
    sent = await bot.send_message(
        chat_id, caption, parse_mode=ParseMode.HTML, reply_markup=kb
    )
    return sent, False


async def _edit_np_card(msg: Any, is_photo: bool, chat_id: int) -> None:
    text = _np_template(chat_id)
    kb = _music_controls_kb(chat_id)
    if is_photo:
        await msg.edit_caption(caption=text, parse_mode=ParseMode.HTML, reply_markup=kb)
    else:
        await msg.edit_text(text, parse_mode=ParseMode.HTML, reply_markup=kb)


def _start_timer_task(chat_id: int) -> None:
    st = _get_music_state(chat_id)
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
                    await _edit_np_card(s["msg"], s.get("is_photo", False), chat_id)
                except BadRequest:
                    pass
                except TelegramError:
                    break
        except asyncio.CancelledError:
            pass

    st["timer_task"] = asyncio.create_task(_ticker())


async def _vc_play_next(chat_id: int, bot=None) -> None:
    st = _get_music_state(chat_id)
    if st.get("timer_task"):
        st["timer_task"].cancel()
        st["timer_task"] = None

    nxt = None
    auto_picked = False
    if st["loop"] and st["current"]:
        nxt = st["current"]
    elif st["queue"]:
        nxt = st["queue"].popleft()
    elif st["autoplay"] and st["current"]:
        last_t = st["current"]["title"]
        was_vid = st["current"].get("video", False)
        nxt = await asyncio.to_thread(_extract_autoplay_sync, last_t, st["history"], was_vid)
        if nxt:
            nxt["req_id"] = st["current"]["req_id"]
            nxt["req_name"] = st["current"]["req_name"]
            auto_picked = True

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
    st["paused"] = False
    st["started_at"] = time.time()
    try:
        await _start_vc_stream(chat_id, nxt)
        if bot:
            prefix = "📻 <b>ᴀᴜᴛᴏ-ᴘʟᴀʏɪɴɢ ɴᴇxᴛ ᴛʀᴀᴄᴋ!</b>\n" if auto_picked else ""
            sent, is_p = await _send_np_card(bot, chat_id, nxt, prefix=prefix)
            st["msg"] = sent
            st["is_photo"] = is_p
            _start_timer_task(chat_id)
    except Exception as e:
        logger.error("VC next stream error: %s", e)


async def _handle_play(update: Update, context: ContextTypes.DEFAULT_TYPE, video: bool = False) -> None:
    chat = update.effective_chat
    if chat.type == ChatType.PRIVATE:
        await update.effective_message.reply_html("🎧 Ye command sirf Telegram Groups ke Voice Chat mein kaam karta hai!")
        return
    if not HAS_VC_MUSIC or not HAS_YTDLP:
        await update.effective_message.reply_html(
            "⚠️ VC Music packages missing hain! Install karo:\n"
            "<code>pip install pyrofork tgcrypto py-tgcalls yt-dlp</code>"
        )
        return
    if not VC_READY:
        await update.effective_message.reply_html(
            f"⚠️ <b>VC Music Assistant ready nahi hai!</b>\n"
            f"🔍 <b>Reason:</b> <code>{html.escape(VC_STATUS_REASON)}</code>\n\n"
            f"<i>Check karo ki Railway Variables mein API_ID, API_HASH, STRING_SESSION sahi hain aur ffmpeg installed hai.</i>"
        )
        return
    if not context.args:
        cmd_name = "/vplay" if video else "/play"
        await update.effective_message.reply_html(f"🎵 Usage: <code>{cmd_name} Kesariya</code> ya koi YouTube link do!")
        return

    query_text = " ".join(context.args)
    u = update.effective_user
    status_msg = await update.effective_message.reply_html(
        f"⚡ <i>Searching &amp; boosting {'video' if video else 'audio'} stream...</i>"
    )
    try:
        track = await asyncio.to_thread(_extract_stream_sync, query_text, video)
        track["req_id"] = u.id
        track["req_name"] = u.first_name
    except Exception as e:
        await status_msg.edit_text(f"❌ Song fetch nahi ho paya: <code>{html.escape(str(e)[:120])}</code>", parse_mode=ParseMode.HTML)
        return

    await _ensure_assistant_in_chat(chat, context)
    st = _get_music_state(chat.id)
    mode_tag = "🎬 ᴠɪᴅᴇᴏ" if video else "🎧 ᴀᴜᴅɪᴏ"

    if st["current"] is not None:
        st["queue"].append(track)
        try:
            await update.effective_message.delete()
        except TelegramError:
            pass
        await status_msg.edit_text(
            f"➕ <b>ᴀᴅᴅᴇᴅ ᴛᴏ ǫᴜᴇᴜᴇ (#{len(st['queue'])})</b>  •  <b>{BRAND}</b>\n{LINE}\n"
            f"🎵 <b>{html.escape(track['title'])}</b> ({mode_tag})\n"
            f"⏱ <code>{track['duration']}</code> | 👤 {mention_html(u.id, u.first_name)}",
            parse_mode=ParseMode.HTML,
            reply_markup=_music_controls_kb(chat.id),
        )
        return

    st["current"] = track
    st["history"].append(track["title"])
    st["paused"] = False
    st["started_at"] = time.time()
    try:
        await _start_vc_stream(chat.id, track)
        try:
            await status_msg.delete()
        except TelegramError:
            pass
        try:
            await update.effective_message.delete()
        except TelegramError:
            pass
        sent, is_p = await _send_np_card(context.bot, chat.id, track)
        st["msg"] = sent
        st["is_photo"] = is_p
        _start_timer_task(chat.id)
    except Exception as e:
        st["current"] = None
        await status_msg.edit_text(
            f"❌ <b>VC Play Error:</b> <code>{html.escape(str(e)[:160])}</code>\n"
            f"<i>Check karo ki group mein Voice Chat ON hai aur Assistant ID group mein join hai.</i>",
            parse_mode=ParseMode.HTML,
        )


async def cmd_play(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _handle_play(update, context, video=False)


async def cmd_vplay(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _handle_play(update, context, video=True)


async def cmd_pause(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not VC_READY:
        return
    cid = update.effective_chat.id
    try:
        await VC_CALLS.pause_stream(cid)
        _get_music_state(cid)["paused"] = True
        await update.effective_message.reply_html("⏸ <b>Stream Paused!</b>")
    except Exception:
        await update.effective_message.reply_html("❌ Koi active VC stream nahi chal raha.")


async def cmd_resume(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not VC_READY:
        return
    cid = update.effective_chat.id
    try:
        await VC_CALLS.resume_stream(cid)
        _get_music_state(cid)["paused"] = False
        await update.effective_message.reply_html("▶️ <b>Stream Resumed!</b>")
    except Exception:
        await update.effective_message.reply_html("❌ Resume karne ke liye koi paused stream nahi hai.")


async def cmd_skip(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not VC_READY:
        return
    cid = update.effective_chat.id
    st = _get_music_state(cid)
    st["loop"] = False
    if not st["queue"] and not st["autoplay"]:
        st["current"] = None
        if st.get("timer_task"):
            st["timer_task"].cancel()
        try:
            if PYTGCALLS_V2:
                await VC_CALLS.leave_call(cid)
            else:
                await VC_CALLS.leave_group_call(cid)
        except Exception:
            pass
        await update.effective_message.reply_html("⏭ Queue khatam! Assistant ne VC leave kar diya.")
        return
    await update.effective_message.reply_html("⏭ <i>Skipping to next track...</i>")
    await _vc_play_next(cid, context.bot)


async def cmd_stop(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not VC_READY:
        return
    cid = update.effective_chat.id
    st = _get_music_state(cid)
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
    await update.effective_message.reply_html(f"⏹ <b>Music Stopped &amp; Queue Cleared!</b> • <b>{BRAND}</b>")


async def cmd_queue(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    st = _get_music_state(update.effective_chat.id)
    if not st["current"]:
        await update.effective_message.reply_html("📭 Abhi VC mein koi song nahi chal raha!")
        return
    cur = st["current"]
    lines = [
        f"📜 <b>ᴡɪᴢᴀʀᴅ ᴍᴜsɪᴄ ǫᴜᴇᴜᴇ</b>  •  <b>{BRAND}</b>\n{LINE}",
        f"▶️ <b>Now:</b> {html.escape(cur['title'])} (<code>{cur['duration']}</code>)",
    ]
    if st["queue"]:
        lines.append("\n<b>Up Next:</b>")
        for i, t in enumerate(list(st["queue"])[:10], 1):
            lines.append(f"  {i}. {html.escape(t['title'])} (<code>{t['duration']}</code>)")
    else:
        lines.append(f"\n<i>Queue mein aur koi song nahi hai (AutoPlay: {'ON' if st['autoplay'] else 'OFF'}).</i>")
    await update.effective_message.reply_html("\n".join(lines))


async def cmd_np(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cid = update.effective_chat.id
    st = _get_music_state(cid)
    if not st["current"]:
        await update.effective_message.reply_html("🔇 Abhi koi song play nahi ho raha.")
        return
    sent, is_p = await _send_np_card(context.bot, cid, st["current"])
    st["msg"] = sent
    st["is_photo"] = is_p


async def cmd_loop(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    st = _get_music_state(update.effective_chat.id)
    st["loop"] = not st["loop"]
    await update.effective_message.reply_html(f"🔁 Loop is now <b>{'ON ✅' if st['loop'] else 'OFF ❌'}</b>!")


async def cmd_autoplay(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    st = _get_music_state(update.effective_chat.id)
    st["autoplay"] = not st["autoplay"]
    await update.effective_message.reply_html(f"📻 Auto-Play is now <b>{'ON ✅' if st['autoplay'] else 'OFF ❌'}</b>!")


async def cmd_bass(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cid = update.effective_chat.id
    st = _get_music_state(cid)
    st["bass"] = not st["bass"]
    if st["current"] and VC_READY:
        try:
            await _start_vc_stream(cid, st["current"])
        except Exception:
            pass
    await update.effective_message.reply_html(f"🔥 Bass Boost is now <b>{'ON ✅' if st['bass'] else 'OFF ❌'}</b>!")


async def cmd_volume(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not VC_READY or not context.args or not context.args[0].isdigit():
        await update.effective_message.reply_html("🔊 Usage: <code>/volume 150</code> (1 se 200 ke beech)")
        return
    vol = max(1, min(200, int(context.args[0])))
    cid = update.effective_chat.id
    _get_music_state(cid)["volume"] = vol
    try:
        await VC_CALLS.change_volume_call(cid, vol)
        await update.effective_message.reply_html(f"🔊 VC Volume set to <b>{vol}%</b>!")
    except Exception as e:
        await update.effective_message.reply_html(f"❌ Volume error: <code>{html.escape(str(e)[:100])}</code>")


async def cb_music(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    _, action, cid_s = query.data.split(":")
    cid = int(cid_s)
    if not VC_READY:
        await query.answer("VC engine offline!", show_alert=True)
        return
    st = _get_music_state(cid)
    is_photo = bool(query.message and query.message.photo)
    try:
        if action == "noop":
            await query.answer("⏱ Live Song Progress")
            return
        elif action == "close":
            await query.answer("Closed!")
            try:
                await query.message.delete()
            except TelegramError:
                pass
            return
        elif action == "pause":
            await VC_CALLS.pause_stream(cid)
            st["paused"] = True
            await query.answer("⏸ Paused!")
        elif action == "resume":
            await VC_CALLS.resume_stream(cid)
            st["paused"] = False
            await query.answer("▶️ Resumed!")
        elif action == "loop":
            st["loop"] = not st["loop"]
            await query.answer(f"🔁 Loop: {'ON' if st['loop'] else 'OFF'}")
        elif action == "auto":
            st["autoplay"] = not st["autoplay"]
            await query.answer(f"📻 AutoPlay: {'ON' if st['autoplay'] else 'OFF'}")
        elif action == "bass":
            st["bass"] = not st["bass"]
            if st["current"]:
                await _start_vc_stream(cid, st["current"])
            await query.answer(f"🔥 Bass Boost: {'ON' if st['bass'] else 'OFF'}")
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
            await _vc_play_next(cid, context.bot)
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
            await query.answer("⏹ Stopped!")
            stop_txt = f"⏹ <b>Music Stopped!</b> • <b>{BRAND}</b>"
            if is_photo:
                await query.edit_message_caption(caption=stop_txt, parse_mode=ParseMode.HTML)
            else:
                await query.edit_message_text(stop_txt, parse_mode=ParseMode.HTML)
            return

        if st["current"] and query.message:
            try:
                await _edit_np_card(query.message, is_photo, cid)
            except BadRequest:
                pass
    except Exception as e:
        await query.answer(f"Error: {str(e)[:80]}", show_alert=True)


# ==============================================================================
#  11. BOT STARTUP: '/' COMMAND MENU BUTTON + ASSISTANT VC CLIENT BOOT
# ==============================================================================
BOT_MENU_COMMANDS: List[BotCommand] = [
    BotCommand("start", "✨ Open Wizard Mega Bot Menu"),
    BotCommand("help", "📖 View All Commands"),
    BotCommand("play", "🎧 Play Audio Song in VC (Fastest)"),
    BotCommand("vplay", "🎬 Play Video Song in VC"),
    BotCommand("vply", "🎬 Play Video Song in VC (Shortcut)"),
    BotCommand("pause", "⏸ Pause VC Music"),
    BotCommand("resume", "▶️ Resume VC Music"),
    BotCommand("skip", "⏭ Skip to Next Song"),
    BotCommand("stop", "⏹ Stop VC Music & Leave"),
    BotCommand("queue", "📜 View Music Queue"),
    BotCommand("np", "🎶 Now Playing Controls"),
    BotCommand("loop", "🔁 Toggle Song Loop"),
    BotCommand("autoplay", "📻 Toggle Auto-Play Next Song"),
    BotCommand("volume", "🔊 Set VC Volume (1-200)"),
    BotCommand("chorpolice", "👑 Play Raja Mantri Chor Sipahi"),
    BotCommand("td", "🔥 Truth or Dare (50+50 Unique)"),
    BotCommand("truth", "💬 Instant Truth Challenge"),
    BotCommand("dare", "🔥 Instant Dare Challenge"),
    BotCommand("spin", "🍾 Spin the Bottle"),
    BotCommand("ttt", "❌⭕ Play Tic-Tac-Toe"),
    BotCommand("rps", "🪨📄✂️ Rock Paper Scissors"),
    BotCommand("wordchain", "🔤 Start Group Word Chain"),
    BotCommand("profile", "🪪 Your XP, Level & Coins"),
    BotCommand("daily", "🎁 Claim +500 Daily Coins"),
    BotCommand("work", "💼 Earn Coins by Working"),
    BotCommand("rob", "🥷 Rob Coins (Reply to User)"),
    BotCommand("bet", "🎲 Bet Coins"),
    BotCommand("shop", "🛒 Buy Premium Titles"),
    BotCommand("leaderboard", "🏆 Top Coins & XP"),
    BotCommand("settings", "⚙️ Group Admin Settings Panel"),
    BotCommand("warn", "⚠️ Warn a Member"),
    BotCommand("mute", "🔇 Mute a Member"),
    BotCommand("ban", "🚫 Ban a Member"),
    BotCommand("purge", "🧹 Bulk Delete Messages"),
    BotCommand("couple", "💑 Couple of the Day"),
    BotCommand("ship", "💘 Love Compatibility Meter"),
    BotCommand("roast", "🔥 Funny Hinglish Roast"),
    BotCommand("afk", "💤 Set AFK Status"),
    BotCommand("tts", "🎙 Text to Hindi/English Voice"),
    BotCommand("qr", "📱 Generate QR Code"),
    BotCommand("sticker", "🖼 Photo to Sticker"),
    BotCommand("meme", "😂 Create Meme on Photo"),
    BotCommand("img2pdf", "📄 Convert Photos to PDF"),
    BotCommand("weather", "🌤 Live Weather Info"),
    BotCommand("wiki", "📚 Wikipedia Summary"),
    BotCommand("tr", "🌐 Instant Translator"),
    BotCommand("calc", "🧮 Math Calculator"),
    BotCommand("remind", "⏰ Set Timed Reminder"),
    BotCommand("confesslink", "💌 Post Anonymous Confession Box"),
    BotCommand("giveaway", "🎉 Start Timed Giveaway"),
    BotCommand("pomodoro", "🍅 Start Focus Timer"),
]


async def on_startup(app: Application) -> None:
    global ASSISTANT_CLIENT, VC_CALLS, VC_READY, VC_STATUS_REASON, BOT_USERNAME
    try:
        me = await app.bot.get_me()
        BOT_USERNAME = me.username or ""
    except Exception:
        BOT_USERNAME = ""
    # 1. Register '/' Command Menu right next to the typing bar!
    try:
        await app.bot.set_my_commands(BOT_MENU_COMMANDS)
        await app.bot.set_chat_menu_button(menu_button=MenuButtonCommands())
        logger.info("✅ '/' Command Menu registered (%d commands)!", len(BOT_MENU_COMMANDS))
    except Exception as e:
        logger.warning("Could not set '/' menu commands: %s", e)

    # 2. Boot Assistant Userbot + PyTgCalls for Fastest VC Music/Video
    valid_vc_creds = (
        HAS_VC_MUSIC
        and HAS_YTDLP
        and API_ID > 0
        and API_HASH
        and API_HASH != "PASTE_YOUR_API_HASH_HERE"
        and STRING_SESSION
        and STRING_SESSION != "PASTE_YOUR_PYROGRAM_STRING_SESSION_HERE"
    )
    if valid_vc_creds:
        try:
            ASSISTANT_CLIENT = PyroClient(
                name="wizard_assistant",
                api_id=API_ID,
                api_hash=API_HASH,
                session_string=STRING_SESSION,
                in_memory=True,
            )
            VC_CALLS = PyTgCalls(ASSISTANT_CLIENT)

            if PYTGCALLS_V2:
                try:
                    from pytgcalls.types import Update as TgCallUpdate
                    @VC_CALLS.on_update()
                    async def _on_v2_update(_, update_ev: TgCallUpdate):
                        if "StreamEnded" in type(update_ev).__name__:
                            await _vc_play_next(update_ev.chat_id, app.bot)
                except Exception:
                    pass
            else:
                @VC_CALLS.on_stream_end()
                async def _on_end(_, update_ev):
                    await _vc_play_next(update_ev.chat_id, app.bot)

            await ASSISTANT_CLIENT.start()
            await VC_CALLS.start()
            VC_READY = True
            VC_STATUS_REASON = "OK"
            logger.info("🎵 VC Music Assistant started & READY!")
        except Exception as e:
            VC_STATUS_REASON = f"{type(e).__name__}: {e}"
            logger.error("❌ VC Music Assistant failed to start: %s", VC_STATUS_REASON)
            VC_READY = False
    else:
        missing = []
        if not HAS_VC_MUSIC:
            missing.append(f"VC import failed ({VC_IMPORT_ERROR})")
        if not HAS_YTDLP:
            missing.append("yt-dlp missing")
        if API_ID <= 0:
            missing.append("API_ID missing/0")
        if not API_HASH or API_HASH == "PASTE_YOUR_API_HASH_HERE":
            missing.append("API_HASH missing")
        if not STRING_SESSION or STRING_SESSION == "PASTE_YOUR_PYROGRAM_STRING_SESSION_HERE":
            missing.append("STRING_SESSION missing")
        VC_STATUS_REASON = ", ".join(missing) or "Unknown config issue"
        logger.info("ℹ️ VC Music Assistant skipped: %s", VC_STATUS_REASON)


async def on_shutdown(app: Application) -> None:
    if ASSISTANT_CLIENT and VC_READY:
        try:
            await ASSISTANT_CLIENT.stop()
        except Exception:
            pass


# ==============================================================================
#  MAIN APPLICATION BOOTSTRAP
# ==============================================================================
def main() -> None:
    if not BOT_TOKEN or BOT_TOKEN == "PASTE_YOUR_BOT_TOKEN_HERE":
        print("❌ ERROR: Apna Telegram BOT_TOKEN file ke top par paste karo (ya BOT_TOKEN env variable set karo)!")
        return

    app: Application = (
        ApplicationBuilder()
        .token(BOT_TOKEN)
        .post_init(on_startup)
        .post_shutdown(on_shutdown)
        .build()
    )

    # Start & Help
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CallbackQueryHandler(cb_help, pattern=r"^help:"))

    # Welcome / Goodbye
    app.add_handler(ChatMemberHandler(on_chat_member_update, ChatMemberHandler.CHAT_MEMBER))
    app.add_handler(CallbackQueryHandler(cb_welcome_rules, pattern=r"^welcome:rules$"))

    # Moderation & Filters
    app.add_handler(CommandHandler("settings", cmd_settings))
    app.add_handler(CallbackQueryHandler(cb_settings, pattern=r"^set:"))
    app.add_handler(CommandHandler("rules", cmd_rules))
    app.add_handler(CommandHandler("setrules", cmd_setrules))
    app.add_handler(CommandHandler("warn", cmd_warn))
    app.add_handler(CommandHandler("unwarn", cmd_unwarn))
    app.add_handler(CommandHandler("mute", cmd_mute))
    app.add_handler(CommandHandler("unmute", cmd_unmute))
    app.add_handler(CommandHandler("kick", cmd_kick))
    app.add_handler(CommandHandler("ban", cmd_ban))
    app.add_handler(CommandHandler("unban", cmd_unban))
    app.add_handler(CommandHandler("purge", cmd_purge))
    app.add_handler(CommandHandler("pin", cmd_pin))
    app.add_handler(CommandHandler("filter", cmd_filter))
    app.add_handler(CommandHandler("stop", cmd_stop_filter))
    app.add_handler(CommandHandler("filters", cmd_list_filters))

    # Economy & Shop
    app.add_handler(CommandHandler("profile", cmd_profile))
    app.add_handler(CommandHandler("daily", cmd_daily))
    app.add_handler(CommandHandler("work", cmd_work))
    app.add_handler(CommandHandler("rob", cmd_rob))
    app.add_handler(CommandHandler("bet", cmd_bet))
    app.add_handler(CommandHandler("pay", cmd_pay))
    app.add_handler(CommandHandler("shop", cmd_shop))
    app.add_handler(CallbackQueryHandler(cb_shop, pattern=r"^shop:"))
    app.add_handler(CommandHandler("leaderboard", cmd_leaderboard))
    app.add_handler(CallbackQueryHandler(cb_leaderboard, pattern=r"^lb:"))

    # Games & Fun
    app.add_handler(CommandHandler("chorpolice", cmd_chorpolice))
    app.add_handler(CallbackQueryHandler(cb_chorpolice, pattern=r"^cp:"))
    app.add_handler(CommandHandler("td", cmd_td))
    app.add_handler(CommandHandler("truth", cmd_truth))
    app.add_handler(CommandHandler("dare", cmd_dare))
    app.add_handler(CallbackQueryHandler(cb_td, pattern=r"^td:"))
    app.add_handler(CommandHandler("spin", cmd_spin))
    app.add_handler(CommandHandler("ttt", cmd_ttt))
    app.add_handler(CallbackQueryHandler(cb_ttt, pattern=r"^ttt:"))
    app.add_handler(CommandHandler("rps", cmd_rps))
    app.add_handler(CallbackQueryHandler(cb_rps, pattern=r"^rps:"))
    app.add_handler(CommandHandler("wordchain", cmd_wordchain))
    app.add_handler(CommandHandler("couple", cmd_couple))
    app.add_handler(CommandHandler("ship", cmd_ship))
    app.add_handler(CommandHandler("roast", cmd_roast))
    app.add_handler(CommandHandler("compliment", cmd_compliment))
    app.add_handler(CommandHandler("afk", cmd_afk))

    # Utilities & Media
    app.add_handler(CommandHandler("qr", cmd_qr))
    app.add_handler(CommandHandler("tts", cmd_tts))
    app.add_handler(CommandHandler("sticker", cmd_sticker))
    app.add_handler(CommandHandler("toimg", cmd_toimg))
    app.add_handler(CommandHandler("meme", cmd_meme))
    app.add_handler(CommandHandler("img2pdf", cmd_img2pdf))
    app.add_handler(CommandHandler("donepdf", cmd_donepdf))
    app.add_handler(CommandHandler("mergepdf", cmd_mergepdf))
    app.add_handler(CommandHandler("donemerge", cmd_donemerge))
    app.add_handler(CommandHandler("wiki", cmd_wiki))
    app.add_handler(CommandHandler("weather", cmd_weather))
    app.add_handler(CommandHandler("calc", cmd_calc))
    app.add_handler(CommandHandler("pass", cmd_pass))
    app.add_handler(CommandHandler("tr", cmd_translate))
    app.add_handler(CommandHandler("remind", cmd_remind))
    app.add_handler(CommandHandler("todo", cmd_todo))
    app.add_handler(CommandHandler("note", cmd_note))
    app.add_handler(InlineQueryHandler(on_inline_query))
    app.add_handler(CallbackQueryHandler(cb_whisper, pattern=r"^whisper:"))

    # Engagement & Owner
    app.add_handler(CommandHandler("confesslink", cmd_confesslink))
    app.add_handler(CommandHandler("confess", cmd_confess))
    app.add_handler(CallbackQueryHandler(cb_confess, pattern=r"^conf:"))
    app.add_handler(CommandHandler("giveaway", cmd_giveaway))
    app.add_handler(CallbackQueryHandler(cb_giveaway, pattern=r"^gw:"))
    app.add_handler(CommandHandler("pomodoro", cmd_pomodoro))
    app.add_handler(CommandHandler("stats", cmd_stats))
    app.add_handler(CommandHandler("broadcast", cmd_broadcast))

    # Fastest VC Music & Video Handlers
    app.add_handler(CommandHandler("play", cmd_play))
    app.add_handler(CommandHandler(["vplay", "vply"], cmd_vplay))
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

    # Global Message Handler
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, on_message))

    logger.info("🚀 WIZARD MEGA BOT (%s) IS STARTING...", BRAND)
    app.run_polling(
        allowed_updates=["message", "callback_query", "chat_member", "inline_query"],
        drop_pending_updates=True,
    )


if __name__ == "__main__":
    main()
