import json
import os
import re
import hashlib
from pathlib import Path
from datetime import datetime, timezone

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config/sources.json").read_text(encoding="utf-8"))
STATE_PATH = ROOT / "data/state.json"
CODE_RE = re.compile(r"(?<![A-Z0-9])([A-Z0-9]{6,20})(?![A-Z0-9])", re.I)
HEADERS = {"User-Agent": "Game-Code-Notifier/1.0 (+personal code tracker)"}

def load_state():
    if STATE_PATH.exists():
        try:
            return json.loads(STATE_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            print("WARNING: state file was invalid; starting a new state.")
    return {"seen": {}, "last_run": None}

def fetch_codes(url):
    response = requests.get(url, headers=HEADERS, timeout=25)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    for node in soup(["script", "style", "noscript", "svg"]):
        node.decompose()
    text = soup.get_text(" ", strip=True)
    # Keep only code-like tokens; page-specific context is retained in the source URL.
    return set(m.group(1).upper() for m in CODE_RE.finditer(text))

def ntfy(message, title="Game code alert"):
    topic = os.getenv("NTFY_TOPIC", "").strip()
    if not topic:
        print("NTFY_TOPIC not configured; notification skipped.")
        return
    server = os.getenv("NTFY_SERVER", "https://ntfy.sh").rstrip("/")
    response = requests.post(
        f"{server}/{topic}",
        data=message.encode("utf-8"),
        headers={"Title": title, "Priority": "high", "Tags": "video_game"},
        timeout=20,
    )
    response.raise_for_status()

def main():
    state = load_state()
    seen = state.setdefault("seen", {})
    newly_found = []

    for game, settings in CONFIG["games"].items():
        for source in settings.get("sources", []):
            name, url = source["name"], source["url"]
            try:
                codes = fetch_codes(url)
                print(f"{game} / {name}: found {len(codes)} code-like tokens")
            except Exception as exc:
                print(f"ERROR fetching {game} / {name} ({url}): {exc}")
                continue

            for code in sorted(codes):
                key = f"{game}:{code}"
                if key not in seen:
                    record = {
                        "game": game,
                        "code": code,
                        "source": name,
                        "url": url,
                        "first_seen": datetime.now(timezone.utc).isoformat(),
                        "redemption": settings.get("redeem_mode", "manual")
                    }
                    seen[key] = record
                    newly_found.append(record)

    # One message per game/code avoids oversized push payloads.
    for item in newly_found:
        message = (
            f"{item['game']} NEW CODE: {item['code']}\n"
            f"Source: {item['source']}\n{item['url']}\n"
            f"Redemption: {item['redemption']}"
        )
        try:
            ntfy(message, title=f"{item['game']} new code")
        except Exception as exc:
            print(f"ERROR sending ntfy for {item['game']} {item['code']}: {exc}")

    state["last_run"] = datetime.now(timezone.utc).isoformat()
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, indent=2), encoding="utf-8")
    print(f"Run complete. New code-like tokens: {len(newly_found)}")

if __name__ == "__main__":
    main()
