"""Tests against the running containers. Start them first: docker compose up"""

import json
import subprocess
import time
import urllib.request
import uuid

import pytest

from send import send


def received(place):
    with urllib.request.urlopen("http://127.0.0.1:8090/", timeout=5) as answer:
        return json.load(answer)[place]


@pytest.fixture(scope="module", autouse=True)
def wait_for_n8n():
    for _ in range(60):
        try:
            if send({"source": "test", "level": "info", "message": "are you there?"})[0] == 200:
                return
        except OSError:
            pass
        time.sleep(1)
    pytest.fail("n8n is not running. Start it with: docker compose up")


@pytest.fixture
def message():
    return f"test {uuid.uuid4()}"  # new every time, so an earlier run cannot disturb


@pytest.mark.parametrize("level, place", [("critical", "on-call"), ("warning", "mailbox")])
def test_goes_to_the_right_place_once(message, level, place):
    alert = {"source": "server-1", "level": level, "message": message}
    assert send(alert) == (200, f"sent to {place}")
    assert send(alert) == (200, "ignored, already sent")
    assert received(place).count(f"server-1: {message}") == 1


def test_info_is_ignored(message):
    assert send({"source": "server-1", "level": "info", "message": message})[1] == "ignored, only info"


@pytest.mark.parametrize("alert", [
    {}, [], {"source": "a", "message": "b"}, {"source": "a", "message": "b", "level": "terrible"},
    {"source": "a", "message": " ", "level": "info"}, {"source": "a", "message": "b", "level": "toString"},
])
def test_bad_alerts_are_refused(alert):
    assert send(alert)[0] == 400


def test_an_alert_that_was_not_delivered_is_not_forgotten(message):
    alert = {"source": "server-1", "level": "critical", "message": message}
    subprocess.run(["docker", "compose", "stop", "--timeout", "1", "receiver"], check=True)
    try:
        assert send(alert)[0] == 500
    finally:
        subprocess.run(["docker", "compose", "start", "receiver"], check=True)
    time.sleep(2)
    assert send(alert) == (200, "sent to on-call")
