# Game-Code-Notifier

GitHub Actions-based code watcher for Zenless Zone Zero (ZZZ), Honkai: Star Rail (HSR),
BrownDust2 (BD2), Wuthering Waves (WuWa), and Goddess of Victory: NIKKE.

## What it does

- Checks configured Game8, Prydwen, Crimson Witch, and Pocket Gamer pages.
- Extracts code-like tokens and filters them by per-game page configuration.
- Deduplicates discoveries using `data/state.json`.
- Sends new-code alerts to an ntfy topic.
- Keeps source URLs with each discovery so you can verify the code.

**Important redemption limitation:** this starter version detects and alerts; it does not
silently redeem codes. HoYoverse redemption requires an authenticated account and character
selection, and automated browser sessions/cookies are fragile and sensitive. No password,
cookie, or account token should be committed to this repository. WuWa and NIKKE are
notification-only in this build. BD2 opens the supplied redemption page and records the
nickname setting, but automated submission is not enabled until its form flow is verified.
The BD2 nickname configured here is `13ryce`.

## 1. Create the GitHub repository

Create a public or private repository named **Game-Code-Notifier**, then upload all files
from this ZIP (including the hidden `.github` folder).

## 2. Configure ntfy

1. Install the ntfy app on your phone.
2. Subscribe to a unique topic (do not use an easily guessed topic name).
3. In GitHub, open **Settings → Secrets and variables → Actions → New repository secret**.
4. Add:
   - `NTFY_TOPIC`: your topic name, e.g. a long random string
   - `NTFY_SERVER` (optional): defaults to `https://ntfy.sh`

Anyone who knows a public ntfy.sh topic can publish to or subscribe to it. Use a private
ntfy server or access controls if you need stronger privacy.

## 3. Enable Actions and run

- Open **Actions** in the repository and enable workflows.
- Run **Game code monitor → Run workflow** once manually.
- The scheduled workflow checks every 15 minutes. GitHub scheduled jobs can be delayed,
  especially under load, and are not guaranteed to start at an exact minute.

## 4. Configure sources

Edit `config/sources.json`. The supplied entries are starter URLs, not a guarantee that
every page currently exists or exposes codes in static HTML. Update URLs when a publisher
changes its page. The scraper logs unreachable pages and continues with the rest.

## 5. State persistence

The workflow commits `data/state.json` after a successful run. This file contains discovered
codes and source URLs, not credentials. Do not store secrets in it.

## 6. Local test

```bash
python -m pip install -r requirements.txt
python -m src.monitor
```

Set `NTFY_TOPIC` in your shell to test notifications.

## Redemption roadmap

- ZZZ / HSR: implement only against documented/authorized redemption flows, using a
  user-controlled authenticated session and explicit confirmation before submission.
- BD2: verify the current page form fields and response states before enabling automated
  submit. The configured page is:
  https://redeem.bd2.pmang.cloud/bd2/index.html?lang=en-EN
- WuWa: redeem in-game.
- NIKKE: this build alerts only; redeem using the official in-game method.

This repository deliberately does not ask for game passwords or embed account cookies.
