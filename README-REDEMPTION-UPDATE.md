# Redemption update for Game-Code-Notifier

This is a safe add-on for the existing repository. It does not replace your current scanner or workflow.

## What this update does

- Formats ZZZ and HSR alerts with their official redemption pages.
- Adds a BD2 coupon queue/record using the confirmed in-game nickname `13ryce`.
- Sends notifications through the existing `NTFY_TOPIC` GitHub secret.
- Never asks for, stores, or prints browser cookies, passwords, or session tokens.

## Important limitation: BD2 submission

The official BD2 page is `https://redeem.bd2.pmang.cloud/bd2/index.html?lang=en-EN`. Its page source was not readable during verification, so the form's request method, required fields, anti-CSRF behavior, and success response could not be confirmed. Therefore this update intentionally does **not** send an unverified HTTP request or claim a coupon was redeemed. It prepares the coupon and notifies you to submit it on the official page. Once the official form behavior is documented or exposed by the publisher, a narrowly scoped submitter can be added.

For Android/PC, BD2's published instructions commonly direct players to the in-game coupon registration menu. The web page is the official iOS redemption route.

## Install

Copy the `src/redemption/` directory into the existing repository. Merge `data/redemption_state.json` into your repository's `data/` folder. Keep your existing `src/monitor.py`, `config/sources.json`, and `.github/workflows/code-monitor.yml`.

Keep the existing GitHub Actions secret:
- `NTFY_TOPIC`

No additional secrets are required.

## Connect it to your scanner

In `src/monitor.py`, find the section where a newly discovered code is identified (the point where the code is about to be added to `data/state.json`). Add an import near the top:

```python
from src.redemption.notifications import notify_new_code
```

Then, for each newly detected code, call:

```python
notify_new_code(game="ZZZ", code=code)
```

Use `game="HSR"` for Honkai: Star Rail and `game="BD2"` for BrownDust2. The function skips a notification if the code was already recorded in `data/redemption_state.json`.

For GitHub Actions, the existing workflow already passes `NTFY_TOPIC` and `NTFY_SERVER`. Make sure the monitor job has:

```yaml
env:
  NTFY_TOPIC: ${{ secrets.NTFY_TOPIC }}
  NTFY_SERVER: https://ntfy.sh
```

and the workflow has `permissions: contents: write` if it commits the state files.

## BD2 workflow

For each newly detected BD2 coupon:
1. The notifier includes nickname `13ryce` and the official redemption page.
2. Open the page (or use the in-game coupon menu on Android).
3. Submit the coupon yourself.
4. Mark it redeemed only after the game/page confirms success. See `src/redemption/bd2.py`.

## ZZZ and HSR

The alert includes the code and the official redemption URL. Sign in and redeem on the official site. Do not use third-party cookie/session automation; HoYoverse's Help Center warns that third-party redemption software may violate its Terms of Service.

## Test

Run locally:

```bash
python -m src.redemption.test_notification
```

This sends a test message using `NTFY_TOPIC`. It does not redeem anything.

## State and safety

- `data/redemption_state.json` contains code strings and statuses only.
- Do not commit credentials or cookies.
- Never enable shell tracing (`set -x`) around secrets.
- Do not print request headers or authentication values in logs.
