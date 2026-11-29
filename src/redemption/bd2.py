"""BrownDust2 coupon bookkeeping. No automated form submission is performed."""
from __future__ import annotations

import json
from pathlib import Path

NICKNAME = "13ryce"
REDEMPTION_URL = "https://redeem.bd2.pmang.cloud/bd2/index.html?lang=en-EN"
STATE_PATH = Path("data/redemption_state.json")


def mark_redeemed(code: str, confirmation: str) -> None:
    """Mark a coupon redeemed only after the user sees a success confirmation."""
    code = code.strip()
    confirmation = confirmation.strip()
    if not code or not confirmation:
        raise ValueError("Provide the code and the visible success confirmation.")
    state = json.loads(STATE_PATH.read_text(encoding="utf-8")) if STATE_PATH.exists() else {"codes": {}}
    key = f"BD2:{code.upper()}"
    record = state.setdefault("codes", {}).setdefault(key, {
        "game": "BD2", "code": code, "redemption_url": REDEMPTION_URL
    })
    record["status"] = "redeemed"
    record["nickname"] = NICKNAME
    # Store only the user's confirmation text, never credentials or session data.
    record["confirmation"] = confirmation[:200]
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def redemption_instructions(code: str) -> str:
    return (
        f"BrownDust2 coupon: {code}\n"
        f"Nickname: {NICKNAME}\n"
        f"Official page: {REDEMPTION_URL}\n"
        "After the page confirms success, mark the coupon redeemed."
    )
