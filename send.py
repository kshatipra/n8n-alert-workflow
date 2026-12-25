"""Sends one alert. Example: python send.py critical server-1 "disk is full" """

import json
import sys
import urllib.error
import urllib.request

URL = "http://127.0.0.1:5678/webhook/alert"


def send(alert) -> tuple[int, str]:
    request = urllib.request.Request(URL, json.dumps(alert).encode(),
                                     {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=20) as answer:
            return answer.status, json.load(answer)["result"]
    except urllib.error.HTTPError as error:
        text = error.read().decode()
        try:
            return error.code, json.loads(text)["result"]
        except (ValueError, KeyError):
            return error.code, text


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("usage: python send.py LEVEL SOURCE MESSAGE")
    level, source, message = sys.argv[1:]
    print(*send({"level": level, "source": source, "message": message}))
