import json
import os
import sys

import requests

TERM = "202702"   # Winter 2027
CRNS = ["37746","37747","37748","37749","37750","37751","38291"]  # add more CRNs here later, e.g. ["37746", "37747"]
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


def get_class_info(crn):
    payload = {"key": f"crn:{crn}", "srcdb": TERM, "matched": f"crn:{crn}"}
    resp = requests.post(API_URL, data=json.dumps(payload), headers=HEADERS, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return {
        "code": data.get("code", "?"),
        "title": data.get("title", "?"),
        "seats": int(data["ssbsect_seats_avail"]),
    }


def main():
    test_mode = "--test" in sys.argv
    failed = False

    for crn in CRNS:
        try:
            info = get_class_info(crn)
        except Exception as e:
            print(f"CRN {crn}: error: {e}")
            failed = True
            continue

        print(f"CRN {crn} ({info['code']}): {info['seats']} seat(s) available")

        if test_mode:
            notify("Test alert",
                   f"Script works. {info['code']} (CRN {crn}) has {info['seats']} seats.")
        elif info["seats"] > 0:
            notify(
                f"SEAT OPEN: {info['code']} (CRN {crn})",
                f"{info['seats']} seat(s) just opened in {info['title']}. Register now!",
                priority="urgent",
            )

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
