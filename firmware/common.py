# Shared config and helpers for ESPalert.
# Copy this file to EVERY board (button board and all four LED boards).

import time
import network
import espnow
from machine import Pin

# --- Radio --------------------------------------------------------------
CHANNEL = 1          # all boards must use the same Wi-Fi channel
MAGIC = b"EA"        # prefix so stray ESP-NOW packets are ignored

BUTTON_MAC = "cc:8d:a2:fa:a0:28"
LED_MACS = (
    "cc:8d:a2:f9:80:34",  # led 1
    "14:c1:9f:ee:8b:e0",  # led 2
    "7c:0c:5f:dc:89:78",  # led 3
    "90:64:9b:a9:b5:10",  # led 4
)

# --- States -------------------------------------------------------------
GREEN, YELLOW, RED = 0, 1, 2
STATE_NAMES = ("green", "yellow", "red")


def mac_bytes(s):
    return bytes(int(b, 16) for b in s.split(":"))


def espnow_init():
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    sta.disconnect()
    sta.config(channel=CHANNEL)
    e = espnow.ESPNow()
    e.active(True)
    return e


def encode(state):
    return MAGIC + bytes((state,))


def decode(msg):
    """Return the state in a valid message, else None."""
    if msg and len(msg) == 3 and msg[:2] == MAGIC and msg[2] in (GREEN, YELLOW, RED):
        return msg[2]
    return None


class Button:
    """Debounced active-low button (wired between the pin and GND)."""

    def __init__(self, pin, debounce_ms=30):
        self.pin = Pin(pin, Pin.IN, Pin.PULL_UP)
        self.debounce_ms = debounce_ms
        self._stable = self._last = self.pin.value()
        self._t = time.ticks_ms()

    def pressed(self):
        """True exactly once per press. Call this often."""
        v = self.pin.value()
        now = time.ticks_ms()
        if v != self._last:
            self._last = v
            self._t = now
            return False
        if v != self._stable and time.ticks_diff(now, self._t) >= self.debounce_ms:
            self._stable = v
            return v == 0
        return False
