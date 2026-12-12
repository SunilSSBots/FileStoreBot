<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0F172A,50:2563EB,100:06B6D4&height=210&section=header&text=SS%20FileStore%20Bot&fontSize=52&fontColor=FFFFFF&fontAlignY=38&desc=High-Performance%20Async%20Telegram%20File%20Store%20%26%20Admin%20Control%20Suite&descAlignY=60&descSize=16&animation=fadeIn" width="100%" />

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+" /></a>
  <a href="https://docs.pyrogram.org/"><img src="https://img.shields.io/badge/Pyrofork-2.3.45-2563EB?style=for-the-badge&logo=telegram&logoColor=white" alt="Pyrofork" /></a>
  <a href="https://www.mongodb.com/"><img src="https://img.shields.io/badge/MongoDB-Motor%20Async-10B981?style=for-the-badge&logo=mongodb&logoColor=white" alt="MongoDB" /></a>
  <a href="https://docs.aiohttp.org/"><img src="https://img.shields.io/badge/Health%20Server-aiohttp-8B5CF6?style=for-the-badge&logo=fastapi&logoColor=white" alt="aiohttp" /></a>
  <a href="https://www.docker.com/"><img src="https://img.shields.io/badge/Docker-Ready-0EA5E9?style=for-the-badge&logo=docker&logoColor=white" alt="Docker" /></a>
</p>

<p align="center">
  <a href="https://t.me/SSBotsUpdates"><img src="https://img.shields.io/badge/Updates%20Channel-@SSBotsUpdates-0088CC?style=flat-square&logo=telegram&logoColor=white" alt="Updates Channel" /></a>
  <a href="https://t.me/SSBotsChatt"><img src="https://img.shields.io/badge/Support%20Group-@SSBotsChatt-14B8A6?style=flat-square&logo=telegram&logoColor=white" alt="Support Group" /></a>
  <a href="https://youtube.com"><img src="https://img.shields.io/badge/YouTube-SunilWebTricks-EF4444?style=flat-square&logo=youtube&logoColor=white" alt="YouTube" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-F59E0B?style=flat-square" alt="License" /></a>
</p>

<p align="center">
  <b>Store files securely in a private Telegram channel, generate permanent deep links, enforce dynamic Force-Subscribe &amp; Deals Gate verification, and control every setting from an interactive button-driven Admin Panel.</b>
</p>

</div>

---

## ✨ Key Features

<table>
  <tr>
    <td width="50%">
      <h3>🔗 Permanent Shareable Links</h3>
      <p>Send or forward any video, document, audio, or photo—or reply with <code>/link</code>—to instantly store it in your private storage channel and generate a URL-safe deep link.</p>
    </td>
    <td width="50%">
      <h3>🎛️ Button-Driven Admin Control Center</h3>
      <p>Configure everything via interactive inline buttons in <code>/settings</code>—no complex slash commands required. Forward any channel post or reply directly to update channels &amp; API keys live.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <h3>🔒 Dynamic Force-Subscribe &amp; Deals Gate</h3>
      <p>Supports both private (<code>-100...</code>) and public (<code>@username</code>) channels with automatic <code>create_chat_invite_link</code> generation, FloodWait retry, ban handling, optional <code>VERIFY_PIC</code>, and 30s auto-cleanup.</p>
    </td>
    <td width="50%">
      <h3>💰 Dual Shortener Monetization</h3>
      <p>Supports both global verification shortlinks (toggled live in Admin Settings) and per-user personal shorteners (<code>/base_site</code> &amp; <code>/api</code>) via <b>Shortzy</b> &amp; <b>Shareus</b>.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <h3>🧹 Silent Auto-Delete Protection</h3>
      <p>Non-blocking background worker silently removes delivered files after your configured timer (default <code>30 min</code>) with zero chat clutter.</p>
    </td>
    <td width="50%">
      <h3>📢 Live Broadcast &amp; Cloud Health Server</h3>
      <p>Broadcast any message to all registered users with real-time progress tracking, automatic inactive-user cleanup, and a built-in <code>aiohttp</code> health server for Heroku, Render, Koyeb &amp; Cloud Run.</p>
    </td>
  </tr>
</table>

---

## 🎛️ Interactive Admin Control Panel

Open `/settings` (or tap **⚙️ Settings** from the Home menu) to manage the entire bot with buttons:

| Button | Action | How Value Is Accepted |
| :--- | :--- | :--- |
| **⚡ Shortener: 🟢 ON / 🔴 OFF** | Toggle global URL shortener verification | Instant 1-tap toggle |
| **🛍️ Deals Gate: 🟢 ON / 🔴 OFF** | Toggle Deals Channel join verification | Instant 1-tap toggle |
| **📢 Force-Sub Channel** | Set or disable Force-Subscribe channel | Forward any channel message, or send `-100...` / `@username` |
| **🛍️ Deals Channel** | Set or clear Deals Gate channel | Forward any channel message, or send `-100...` / `@username` |
| **📂 Log Channel** | Change file storage & log channel | Forward a message from storage channel or send `-100...` |
| **🔑 Shortener Setup** | Configure global shortener domain & API key | Send `domain.com API_KEY` directly in chat |
| **🔄 Restart Bot** | Cleanly reboot the bot process | 2-step confirmation with live restart completion status |
| **♻️ Refresh / ⬅️ Back** | Sync latest DB state or return to Home menu | Instant inline navigation |

---

## 🤖 Commands Overview

| Command | Access | Description |
| :--- | :---: | :--- |
| `/start` | ![Public](https://img.shields.io/badge/Public-10B981?style=flat-square) | Open Home menu or fetch a file from a deep link |
| `/link` | ![Public](https://img.shields.io/badge/Public-10B981?style=flat-square) | Reply to any file/media to generate a permanent share link |
| `/base_site` | ![Public](https://img.shields.io/badge/Public-10B981?style=flat-square) | Set or remove your personal URL shortener domain |
| `/api` | ![Public](https://img.shields.io/badge/Public-10B981?style=flat-square) | Set or remove your personal URL shortener API token |
| `/settings` | ![Admin](https://img.shields.io/badge/Admin-EF4444?style=flat-square) | Open the interactive button-driven Admin Control Center |
| `/broadcast` | ![Admin](https://img.shields.io/badge/Admin-EF4444?style=flat-square) | Reply to any message to broadcast it to all bot users |
| `/restart` | ![Admin](https://img.shields.io/badge/Admin-EF4444?style=flat-square) | Cleanly reboot the bot process |

---

## ⚙️ Environment Variables

| Variable | Status | Default | Description |
| :--- | :---: | :--- | :--- |
| `API_ID` | ![Required](https://img.shields.io/badge/Required-EF4444?style=flat-square) | — | Telegram API ID from [my.telegram.org](https://my.telegram.org) |
| `API_HASH` | ![Required](https://img.shields.io/badge/Required-EF4444?style=flat-square) | — | Telegram API Hash from [my.telegram.org](https://my.telegram.org) |
| `BOT_TOKEN` | ![Required](https://img.shields.io/badge/Required-EF4444?style=flat-square) | — | Bot token from [@BotFather](https://t.me/BotFather) |
| `ADMINS` | ![Required](https://img.shields.io/badge/Required-EF4444?style=flat-square) | `2032446867` | Space-separated numeric Telegram Admin user IDs |
| `LOG_CHANNEL` | ![Required](https://img.shields.io/badge/Required-EF4444?style=flat-square) | `-1002818525384` | Private storage/log channel ID (bot must be Admin) |
| `DB_URI` | ![Recommended](https://img.shields.io/badge/Recommended-F59E0B?style=flat-square) | `""` | MongoDB connection string (falls back to memory if omitted) |
| `DB_NAME` | ![Optional](https://img.shields.io/badge/Optional-3B82F6?style=flat-square) | `Ssfilestorebot` | MongoDB database name |
| `BOT_USERNAME` | ![Optional](https://img.shields.io/badge/Optional-3B82F6?style=flat-square) | `SS_File_StoreBot` | Bot username without `@` |
| `FSUB_CHANNEL` | ![Optional](https://img.shields.io/badge/Optional-3B82F6?style=flat-square) | `-1002818525384` | Force-Subscribe channel ID (`-100...`) or `@username` |
| `FSUB_CHANNEL_LINK` | ![Optional](https://img.shields.io/badge/Optional-3B82F6?style=flat-square) | `https://t.me/SSBotsUpdates` | Fallback invite URL for Force-Sub channel |
| `VERIFY_PIC` | ![Optional](https://img.shields.io/badge/Optional-3B82F6?style=flat-square) | `""` | Optional image URL shown in Force-Sub / Deals prompts |
| `FSUB_AUTO_DELETE` | ![Optional](https://img.shields.io/badge/Optional-3B82F6?style=flat-square) | `30` | Seconds before Force-Sub prompts auto-delete |
| `OWNER_USERNAME` | ![Optional](https://img.shields.io/badge/Optional-3B82F6?style=flat-square) | `Sunil_Sharma_2_0_Bot` | Support/admin username shown on error or ban notices |
| `DEALS_CHANNEL` | ![Optional](https://img.shields.io/badge/Optional-3B82F6?style=flat-square) | `@Tg_Shoping` | Deals Gate channel ID or `@username` |
| `DEALS_MODE` | ![Optional](https://img.shields.io/badge/Optional-3B82F6?style=flat-square) | `False` | Enable Deals Gate check (`True` / `False`) |
| `SHORTENER_MODE` | ![Optional](https://img.shields.io/badge/Optional-3B82F6?style=flat-square) | `False` | Enable global shortener verification (`True` / `False`) |
| `SHORTLINK_URL` | ![Optional](https://img.shields.io/badge/Optional-3B82F6?style=flat-square) | `""` | Default shortener domain (e.g. `droplink.co`) |
| `SHORTLINK_API` | ![Optional](https://img.shields.io/badge/Optional-3B82F6?style=flat-square) | `""` | Default shortener API key |
| `AUTO_DELETE_MODE` | ![Optional](https://img.shields.io/badge/Optional-3B82F6?style=flat-square) | `True` | Silently delete delivered files after timer (`True` / `False`) |
| `AUTO_DELETE_TIME` | ![Optional](https://img.shields.io/badge/Optional-3B82F6?style=flat-square) | `1800` | Auto-delete delay in seconds |
| `PUBLIC_FILE_STORE` | ![Optional](https://img.shields.io/badge/Optional-3B82F6?style=flat-square) | `True` | Allow all users (`True`) or Admins only (`False`) to generate links |
| `PORT` | ![Optional](https://img.shields.io/badge/Optional-3B82F6?style=flat-square) | `3000` | Port for built-in `aiohttp` health check server (`/`, `/health`) |

---

## 🚀 Deployment Guide

### 🖥️ 1. Local / Linux VPS
```bash
git clone https://github.com/SunilSharmaNP/filestore.git
cd filestore
pip install -r requirements.txt
cp .env.example .env
# Fill in your credentials inside .env
python3 bot.py
```

### 🐳 2. Docker
```bash
docker build -t ss-filestore-bot .
docker run -d \
  --restart=always \
  --name ss-filestore \
  --env-file .env \
  -p 3000:3000 \
  ss-filestore-bot
```

### ☁️ 3. Heroku / Render / Koyeb
1. Fork or connect this repository to your cloud platform.
2. Add the required environment variables from the table above.
3. Ensure the start command uses `Procfile` (`web: python3 bot.py`).
4. Add your bot as an **Admin** (with **Invite Users via Link** permission) in your `LOG_CHANNEL`, `FSUB_CHANNEL`, and `DEALS_CHANNEL`.

---

## 🗂️ Project Structure

```text
filestore/
├── bot.py                 # Entry point, Pyrogram client & aiohttp health server
├── config.py              # Environment variable loader & defaults
├── Script.py              # Polished HTML templates for all bot menus
├── utils.py               # Token verification & dynamic shortener helpers
├── plugins/
│   ├── commands.py        # /start, Force-Sub, Deals Gate, file delivery & navigation
│   ├── settings.py        # Button-driven Admin Control Center & interactive inputs
│   ├── genlink.py         # Automatic & /link permanent share link generator
│   ├── broadcast.py       # Admin mass broadcast with live progress
│   ├── dbusers.py         # Async MongoDB (Motor) layer with memory fallback
│   └── users_api.py       # Per-user shortener API helper
├── Dockerfile
├── Procfile
└── requirements.txt
```

---

<div align="center">

### 💬 Community & Support

[![Telegram Channel](https://img.shields.io/badge/Join%20Updates%20Channel-0088CC?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/SSBotsUpdates)
[![Support Group](https://img.shields.io/badge/Join%20Support%20Group-14B8A6?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/SSBotsChatt)
[![Contact](https://img.shields.io/badge/Contact%20Support-6366F1?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/Sunil_Sharma_2_0_Bot)

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:06B6D4,50:2563EB,100:0F172A&height=100&section=footer" width="100%" />

</div>
