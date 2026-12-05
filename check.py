import json
import os
import re
import sys

import requests

TERM = "202702"   # Winter 2027
CRN = "37746"
TOPIC = os.environ.get("NTFY_TOPIC")

API_URL = "https://classes.oregonstate.edu/api/?page=fose&route=details"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Content-Type": "application/json",
    "Accept": "application/json, text/plain, */*",
    "Origin": "https://classes.oregonstate.edu",
    "Referer": "https://classes.oregonstate.edu/",
}


def notify(title, message, priority="default"):
    if not TOPIC:
        print("No NTFY_TOPIC set, skipping notification.")
        return
    requests.post(
        f"https://ntfy.sh/{TOPIC}",
        data=message.encode("utf-8"),
        headers={
            "Title": title,
            "Priority": priority,
            "Click": "https://classes.oregonstate.edu/",
        },
        timeout=15,
    )


def get_seats():
    payload = {"key": f"crn:{CRN}", "srcdb": TERM, "matched": f"crn:{CRN}"}
    resp = requests.post(API_URL, data=json.dumps(payload), headers=HEADERS, timeout=30)

    print("HTTP status:", resp.status_code)
    print("Content-Type:", resp.headers.get("Content-Type"))
    print("First 600 characters of reply:")
    print(resp.text[:600])
    print("-----")

    try:
        data = resp.json()
    except ValueError:
        print("Reply was not JSON.")
        return None

    text = " ".join(str(v) for v in data.values())
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)

    match = re.search(r"Seats Avail\D{0,20}(\d+)", text, re.IGNORECASE)
    if not match:
        print("Could not find seat info. Cleaned text:")
        print(text[:1500])
        return None
    return int(match.group(1))


def main():
    test_mode = "--test" in sys.argv
    try:
        seats = get_seats()
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

    if seats is None:
        sys.exit(1)

    print(f"CRN {CRN}: {seats} seat(s) available")

    if test_mode:
        notify("Test alert", f"Script works. CRN {CRN} has {seats} seats.")
    elif seats > 0:
        notify(
            f"SEAT OPEN: CRN {CRN}",
            f"{seats} seat(s) just opened. Register now!",
            priority="urgent",
        )


if __name__ == "__main__":
    main()
