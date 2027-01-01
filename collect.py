import base64
import json
import os
import re
import socket
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

DEFAULT_CHANNELS = [
    "SOSkeyNET",
    "freedom_iran_npv",
    "Alpha_V2ray_Iran",
    "Farah_VPN",
    "filembad",
    "canfingV2rayNG",
    "v2ray_configs_pool",
    "Config_magazine",
    "VPNnobody",
    "ProxyMtpVPN",
    "blackRay",
    "DailyV2RY",
    "V2Ray_FreedomIran",
    "configV2rayNG",
    "frev2ray",
    "v2rayngvpn",
]

# Optional override: CHANNELS="chan1,chan2" python collect.py
CHANNELS = [
    c.strip()
    for c in os.environ.get("CHANNELS", ",".join(DEFAULT_CHANNELS)).split(",")
    if c.strip()
]

PATTERN = re.compile(
    r"(?<![A-Za-z0-9])(?:vmess|vless|trojan|ss|hysteria2|hy2|tuic)://[^\s<>\"'`]+",
    re.IGNORECASE,
)
TRIM = ".,;:!?)]}>\"'`،؛»…\u200c\u200d\u200e\u200f\ufeff"

TIMEOUT = 4
WORKERS = 64
FETCH_TIMEOUT = 20
FETCH_RETRIES = 2
FETCH_WORKERS = 8
MIN_ALIVE = 25


def clean_link(link):
    return link.strip().rstrip(TRIM)


def fetch_channel(name):
    last_err = None
    for attempt in range(1, FETCH_RETRIES + 1):
        try:
            r = requests.get(
                f"https://t.me/s/{name}",
                timeout=FETCH_TIMEOUT,
                headers={
                    "User-Agent": (
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/126.0 Safari/537.36"
                    )
                },
            )
            r.raise_for_status()
            break
        except Exception as e:
            last_err = e
            if attempt < FETCH_RETRIES:
                time.sleep(2 * attempt)
    else:
        raise last_err

    soup = BeautifulSoup(r.text, "html.parser")
    found = []
    for div in soup.select(".tgme_widget_message_text"):
        found.extend(PATTERN.findall(div.get_text("\n")))
    return [c for c in (clean_link(x) for x in found) if c]


def fetch_safe(name):
    try:
        return fetch_channel(name), None
    except Exception as e:
        return [], e


def b64decode(s):
    s = s.strip().replace("-", "+").replace("_", "/")
    return base64.b64decode(s + "=" * (-len(s) % 4)).decode("utf-8", "ignore")


def split_host_port(hp):
    hp = hp.strip()
    if hp.startswith("["):
        host, _, port = hp[1:].partition("]:")
    else:
        host, _, port = hp.rpartition(":")
    host = host.strip("[]")
    if not host or not port:
        return None
    return host, int(port)


def host_port(link):
    try:
        scheme = link.split("://", 1)[0].lower()
        if scheme == "vmess":
            d = json.loads(b64decode(link[8:].split("#", 1)[0]))
            return str(d["add"]).strip("[]"), int(d["port"])
        u = urlparse(link)
        host, port = u.hostname, u.port
        if host and port:
            return host, int(port)
        if scheme == "ss":
            body = link[5:].split("#", 1)[0].split("?", 1)[0].strip("/")
            inner = b64decode(body)
            if "@" in inner:
                return split_host_port(inner.rsplit("@", 1)[1])
            return split_host_port(inner)
    except Exception:
        pass
    return None


def is_alive(link):
    hp = host_port(link)
    if hp is None:
        return True
    try:
        with socket.create_connection(hp, timeout=TIMEOUT):
            return True
    except Exception:
        return False


def collect():
    configs = []
    with ThreadPoolExecutor(max_workers=FETCH_WORKERS) as ex:
        results = list(ex.map(fetch_safe, CHANNELS))

    any_success = False
    for name, (found, err) in zip(CHANNELS, results):
        if err is not None:
            print(f"[{name}] fetch error: {err}")
        else:
            any_success = True
            print(f"[{name}] {len(found)} configs")
            configs.extend(found)

    configs = list(dict.fromkeys(configs))
    print(f"{len(configs)} configs found")

    if not configs:
        print("No configs found; keeping existing sub.txt")
        return 1 if not any_success else 0

    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        results = list(ex.map(is_alive, configs))
    alive = sorted(c for c, ok in zip(configs, results) if ok)
    print(f"{len(alive)} alive configs")

    if len(alive) < MIN_ALIVE:
        print(f"Only {len(alive)} alive (< {MIN_ALIVE}); keeping existing sub.txt")
        return 1 if not alive else 0

    data = base64.b64encode("\n".join(alive).encode("utf-8")).decode("ascii")
    tmp = "sub.txt.tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(data)
    os.replace(tmp, "sub.txt")
    return 0


def main():
    return collect()


if __name__ == "__main__":
    sys.exit(main())
