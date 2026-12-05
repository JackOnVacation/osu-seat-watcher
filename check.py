import json
import os
import re
import sys

import requests

TERM = "202702"   # Winter 2027
CRN = "37746"
TOPIC = os.environ.get("NTFY_TOPIC")

API_URL = "https://classes.oregonstate.edu/api/?page=fose&route=details"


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
    resp = requests.post(API_URL, data=json.dumps(payload), timeout=30)
    resp.raise_for_status()
    data = resp.json()

    # Flatten everything in the response into one block of plain text
    text = " ".join(str(v) for v in data.values())
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)

    match = re.search(r"Seats Avail\D{0,20}(\d+)", text, re.IGNORECASE)
    if not match:
        print("Could not find seat info. Here is what I got:")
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
