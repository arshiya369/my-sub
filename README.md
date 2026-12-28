<div align="center">

# my-sub

### Automated Telegram Subscription Collector & Health Checker

[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Requests](https://img.shields.io/badge/Requests-0288D1?style=for-the-badge)](https://requests.readthedocs.io/)
[![BeautifulSoup](https://img.shields.io/badge/BeautifulSoup-475569?style=for-the-badge)](https://www.crummy.com/software/BeautifulSoup/)
[![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/update.yml)
[![Updated hourly](https://img.shields.io/badge/schedule-hourly-27AE60?style=for-the-badge)](.github/workflows/update.yml)

**Scrapes public proxy configuration links, verifies live TCP endpoints in parallel, and publishes a Base64 subscription that refreshes every hour.**

</div>

---

## 📌 Overview

`my-sub` is a small, zero-database automation script that turns public Telegram channel posts into a ready-to-import subscription file. It extracts `vmess://`, `vless://`, `trojan://` and `ss://` links, removes duplicates, decodes each link's host and port, checks TCP reachability with a 50-worker thread pool, and writes the surviving configs as a Base64-encoded `sub.txt`.

A GitHub Actions workflow re-runs the collector **hourly** (and on demand) and commits only when `sub.txt` actually changes.

**📡 Live subscription:** [`https://raw.githubusercontent.com/arshiya369/my-sub/main/sub.txt`](https://raw.githubusercontent.com/arshiya369/my-sub/main/sub.txt)

---

## ⚙️ How it works

```mermaid
flowchart LR
    A[Public Telegram channels] --> B[Scrape message text]
    B --> C[Regex extract vmess / vless / trojan / ss]
    C --> D[Deduplicate]
    D --> E[Decode host:port · 50 TCP workers]
    E --> F[Base64 encode alive configs → sub.txt]
    F --> G[GitHub Actions commits changes hourly]
```

### Features

- 🔍 Regex-based extraction across `.tgme_widget_message_text` blocks
- 🧩 Supports **vmess** (Base64 JSON), **vless / trojan** (URL), and **Shadowsocks** (legacy Base64) formats
- ⚡ Concurrent TCP health checks (`ThreadPoolExecutor`, 50 workers, 4s timeout)
- 🔁 Deduplication while preserving order
- 🤖 Hourly scheduled updates via GitHub Actions (`cron: "0 * * * *"`) + manual `workflow_dispatch`

---

## 📁 Project Structure

```text
.
├── collect.py                  # Collector, decoder and health checker
├── sub.txt                     # Generated Base64 subscription (auto-updated)
├── requirements.txt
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

The script prints how many configs were found and how many passed the health check, then overwrites `sub.txt` (only if at least one config is alive).

### Configuration

Edit the constants at the top of `collect.py`:

| Constant | Default | Description |
| :--- | :--- | :--- |
| `CHANNELS` | `"SOSkeyNET"`, `"freedom_iran_npv"` | Public Telegram channels to scan |
| `PATTERN` | `(vmess\|vless\|trojan\|ss)://...` | Link matching pattern |
| `TIMEOUT` | `4` | TCP connection timeout in seconds |
| `max_workers` | `50` | Parallel health-check threads |

---

## ⏱️ Automation

[`.github/workflows/update.yml`](.github/workflows/update.yml) runs on `schedule` (top of every hour UTC) and `workflow_dispatch`, installs dependencies, executes `collect.py`, and commits `sub.txt` only when its content differs from the previous commit.

---

## ⚠️ Disclaimer

For personal and educational use only. The script reads publicly posted configuration links and performs plain TCP reachability checks — it does not decrypt, probe, or bypass any service. Import and use any configuration at your own risk and in accordance with local regulations.

## 📜 License

See the repository license or [MIT](https://opensource.org/license/mit).
