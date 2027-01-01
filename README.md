<div align="center">

# my-sub

### Automated Telegram Subscription Collector & Health Checker

[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Requests](https://img.shields.io/badge/Requests-0288D1?style=for-the-badge)](https://requests.readthedocs.io/)
[![BeautifulSoup](https://img.shields.io/badge/BeautifulSoup-475569?style=for-the-badge)](https://www.crummy.com/software/BeautifulSoup/)
[![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/update.yml)
[![Updated every 15 minutes](https://img.shields.io/badge/schedule-every_15_min-27AE60?style=for-the-badge)](.github/workflows/update.yml)

**Scrapes public proxy configuration links from 8 Telegram channels, verifies live TCP endpoints in parallel, and publishes a Base64 subscription that refreshes every 15 minutes.**

</div>

---

## 📡 Subscription Links

**Primary (freshest):**

```text
https://raw.githubusercontent.com/arshiya369/my-sub/main/sub.txt
```

> GitHub's CDN caches raw files for up to 5 minutes, so a fresh commit can take a few minutes to appear on the primary link; the alternative GitHub Raw link below usually updates immediately.

**Mirrors** — use these when GitHub Raw is filtered or slow (CDN mirrors may lag behind the primary by a few minutes to a few hours):

| Mirror | URL |
| :--- | :--- |
| jsDelivr | `https://cdn.jsdelivr.net/gh/arshiya369/my-sub@main/sub.txt` |
| Statically | `https://cdn.statically.io/gh/arshiya369/my-sub/main/sub.txt` |
| GitHub Raw (alt.) | `https://github.com/arshiya369/my-sub/raw/refs/heads/main/sub.txt` |

> All mirrors serve the same `sub.txt` straight from the `main` branch; there is no link that expires. You can also keep a local copy of `sub.txt` as a backup.

### 🇮🇷 شروع سریع

1. یکی از لینک‌های بالا را در کلاینت خود (v2rayNG، Hiddify، NekoBox، Streisand و…) به‌عنوان **Subscription** اضافه کن.
2. هر بار که سابسکریپشن را در کلاینت آپدیت کنی، کانفیگ‌های سالم جدید جایگزین لیست قبلی می‌شوند. اگر لینک اصلی (raw.githubusercontent) در دسترس نبود، از آینه‌های جدول بالا استفاده کن.
3. اگر لینک آینه‌ای قدیمی بود، لینک اصلی را دوباره امتحان کن؛ نسخهٔ اصلی همیشه تازه‌ترین است.
4. این پروژه فقط از کانال‌های عمومی تلگرام کانفیگ جمع می‌کند و در GitHub Actions اجرا می‌شود؛ قطعی اینترنت روی گوشی یا کامپیوتر تو، اجرای به‌روزرسانی را متوقف نمی‌کند.

---

## 📌 Overview

`my-sub` is a small, zero-database automation script that turns public Telegram channel posts into a ready-to-import subscription file. It extracts `vmess://`, `vless://`, `trojan://`, `ss://`, `hysteria2://` / `hy2://` and `tuic://` links, removes duplicates, decodes each link's host and port, checks TCP reachability with a 64-worker thread pool, and writes the surviving configs as a Base64-encoded `sub.txt`.

A GitHub Actions workflow re-runs the collector **every 15 minutes** (GitHub cron is best-effort and may fire later under load; `workflow_dispatch` is also enabled) and commits only when `sub.txt` actually changes.

---

## ⚙️ How it works

```mermaid
flowchart LR
    A[8 public Telegram channels] --> B[Scrape message text in parallel]
    B --> C[Regex extract config links]
    C --> D[Clean + deduplicate]
    D --> E[Decode host:port · 64 TCP workers]
    E --> F[Base64 encode alive configs → sub.txt]
    F --> G[GitHub Actions commits changes]
```

### Features

- 🌐 **8 public channels** scanned concurrently with retries (configurable via the `CHANNELS` environment variable or the list at the top of `collect.py`)
- 🔍 Regex-based extraction across `.tgme_widget_message_text` blocks, with trailing punctuation/zero-width characters stripped
- 🧩 Supports **vmess** (Base64 JSON), **vless / trojan** (URL), **Shadowsocks** (SIP002 and legacy Base64), **hysteria2 / hy2** and **tuic** links
- ⚡ Concurrent TCP health checks (`ThreadPoolExecutor`, 64 workers, 4s timeout)
- 🔁 Deduplication while preserving order, stable sorted output for clean diffs
- 🛟 Safety guard: if fewer than 25 configs pass the health check (e.g. a network hiccup on the runner), the previous `sub.txt` is kept instead of being overwritten
- 💓 `.heartbeat` commit every 14 days keeps the repository active so GitHub never disables the scheduled workflow after 60 days without activity
- 🤖 Scheduled updates (`cron: "*/15 * * * *"`) + manual `workflow_dispatch`, guarded by `concurrency` and push retries

---

## 📁 Project Structure

```text
.
├── collect.py                  # Collector, decoder and health checker
├── sub.txt                     # Generated Base64 subscription (auto-updated)
├── .heartbeat                  # Timestamp of the last keep-alive commit (auto-committed)
├── requirements.txt
├── .gitignore
└── .github/workflows/update.yml
```

---

## 🚀 Run Locally

```bash
git clone https://github.com/arshiya369/my-sub.git
cd my-sub
pip install -r requirements.txt
python collect.py
```

The script prints per-channel counts, how many configs were found and how many passed the health check, then overwrites `sub.txt` atomically (only if at least 25 configs are alive). If no channel could be fetched at all, it exits non-zero so the failure shows up in the workflow run.

### Configuration

Edit the constants at the top of `collect.py` (or set the `CHANNELS` env var for a one-off override):

| Constant | Default | Description |
| :--- | :--- | :--- |
| `CHANNELS` | 8 channels (see `DEFAULT_CHANNELS`) | Public Telegram channels to scan; override with `CHANNELS="chan1,chan2"` |
| `PATTERN` | `(vmess\|vless\|trojan\|ss\|hysteria2\|hy2\|tuic)://...` | Link matching pattern |
| `TIMEOUT` | `4` | TCP connection timeout in seconds |
| `WORKERS` | `64` | Parallel health-check threads |
| `MIN_ALIVE` | `25` | Minimum alive configs required before overwriting `sub.txt` |

Default channels: `SOSkeyNET`, `freedom_iran_npv`, `Farah_VPN`, `filembad`, `canfingV2rayNG`, `v2ray_configs_pool`, `configV2rayNG`, `v2rayngvpn`. Each one was verified to publish raw configs in its public preview; the list can be changed at any time in `collect.py` or with the `CHANNELS` environment variable.

---

## ⏱️ Automation

[`.github/workflows/update.yml`](.github/workflows/update.yml) runs on `schedule` (every 15 minutes UTC) and `workflow_dispatch`, installs dependencies, executes `collect.py`, then:

- commits `sub.txt` only when its content differs (message `chore: update subscription`);
- refreshes `.heartbeat` when it is older than 14 days (message `chore: keep workflow alive`);
- retries `git pull --rebase` + `git push` up to 5 times if `main` moved.

GitHub's built-in scheduler is best-effort: runs may be delayed, especially on quieter repos. If faster or more punctual refreshes are needed, create a cron-job.org (or similar) job that calls the GitHub `workflow_dispatch` API for `update-sub`, just like the one used for `news-forwarder`.

---

## ⚠️ Disclaimer

For personal and educational use only. The script reads publicly posted configuration links and performs plain TCP reachability checks — it does not decrypt, probe, or bypass any service. Import and use any configuration at your own risk and in accordance with local regulations.

## 📜 License

See the repository license or [MIT](https://opensource.org/license/mit).
