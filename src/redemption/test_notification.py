"""Send a safe test notification; this does not redeem any code."""
import os
from urllib.request import Request, urlopen
from urllib.parse import quote


def main():
    topic = os.environ.get("NTFY_TOPIC", "").strip()
    if not topic:
        raise SystemExit("NTFY_TOPIC is not set")
    server = os.environ.get("NTFY_SERVER", "https://ntfy.sh").rstrip("/")
    request = Request(
        f"{server}/{quote(topic, safe='')}",
        data=b"Redemption notifier test. No game code was redeemed.",
        headers={
            "Title": "Game Code Notifier redemption test",
            "Priority": "high",
            "Tags": "white_check_mark",
        },
        method="POST",
    )
    with urlopen(request, timeout=20) as response:
        print(f"ntfy test sent (HTTP {response.status})")


if __name__ == "__main__":
    main()
