"""Safe code notifications for ZZZ, HSR, and BD2.

This module sends alerts only. It does not log in to game accounts or redeem
HoYoverse codes. BD2 submission is deliberately left manual until the official
form's supported request/response contract can be verified.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

STATE_PATH = Path("data/redemption_state.json")
OFFICIAL_URLS = {
    "ZZZ": "https://zenless.hoyoverse.com/redemption",
    "HSR": "https://hsr.hoyoverse.com/gift",
    "BD2": "https://redeem.bd2.pmang.cloud/bd2/index.html?lang=en-EN",
}
GAME_NAMES = {
    "ZZZ": "Zenless Zone Zero",
    "HSR": "Honkai: Star Rail",
    "BD2": "BrownDust2",
}
BD2_NICKNAME = "13ryce"


def _load_state() -> dict:
    if not STATE_PATH.exists():
        return {"codes": {}}
    try:
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"codes": {}}


def _save_state(state: dict) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(STATE_PATH)


def _send_ntfy(title: str, message: str, click_url: str) -> None:
    topic = os.environ.get("NTFY_TOPIC", "").strip()
    if not topic:
        raise RuntimeError("NTFY_TOPIC is not set")
    server = os.environ.get("NTFY_SERVER", "https://ntfy.sh").rstrip("/")
    # Topic is a path component. Keep the configured topic as-is except for URL escaping.
    url = f"{server}/{quote(topic, safe='')}"
    request = Request(
        url,
        data=message.encode("utf-8"),
        headers={
            "Title": title,
            "Priority": "high",
            "Tags": "gift",
            "Click": click_url,
            "Content-Type": "text/plain; charset=utf-8",
        },
        method="POST",
    )
    with urlopen(request, timeout=20) as response:
        if response.status < 200 or response.status >= 300:
            raise RuntimeError(f"ntfy returned HTTP {response.status}")


def notify_new_code(game: str, code: str) -> bool:
    """Notify once per game/code. Returns True when a new alert was sent."""
    game = game.strip().upper()
    code = code.strip()
    if game not in OFFICIAL_URLS:
        raise ValueError(f"Unsupported game: {game}")
    if not code or len(code) > 100 or any(ch.isspace() for ch in code):
        raise ValueError("Code must be a non-empty token without whitespace")

    state = _load_state()
    records = state.setdefault("codes", {})
    key = f"{game}:{code.upper()}"
    if key in records:
        return False

    if game == "BD2":
        message = (
            f"New BrownDust2 coupon: {code}\n"
            f"Nickname to enter: {BD2_NICKNAME}\n"
            "Submission is not automated yet; open the official page and submit it."
        )
    else:
        message = (
            f"New {GAME_NAMES[game]} code: {code}\n"
            "Open the official redemption page, sign in, and enter the code."
        )

    _send_ntfy(f"New {GAME_NAMES[game]} code", message, OFFICIAL_URLS[game])
    records[key] = {
        "game": game,
        "code": code,
        "status": "alerted",
        "redemption_url": OFFICIAL_URLS[game],
    }
    _save_state(state)
    return True
