# ESPalert - button board.
# Three illuminated buttons act as a radio group: exactly one state is active.
# Pressing yellow/red selects it; pressing the active yellow/red again returns
# to green. The state is sent to all LED boards over ESP-NOW on every change
# and repeated as a heartbeat so rebooted LED boards catch up.

import time
from machine import Pin
import common as c

#          state      button  led
BUTTONS = {c.GREEN:  (6, 7),
           c.YELLOW: (2, 3),
           c.RED:    (22, 23)}

HEARTBEAT_MS = 1000

e = c.espnow_init()
peers = [c.mac_bytes(m) for m in c.LED_MACS]
for p in peers:
    e.add_peer(p)

buttons = {s: c.Button(b) for s, (b, _) in BUTTONS.items()}
leds = {s: Pin(l, Pin.OUT, value=0) for s, (_, l) in BUTTONS.items()}

state = c.GREEN


def show_leds():
    for s, led in leds.items():
        led.value(1 if s == state else 0)


def broadcast():
    msg = c.encode(state)
    for p in peers:
        try:
            e.send(p, msg, False)  # non-blocking; heartbeat covers lost packets
        except OSError:
            pass


show_leds()
broadcast()
last_sent = time.ticks_ms()
print("button board ready, state:", c.STATE_NAMES[state])

while True:
    for s, btn in buttons.items():
        if btn.pressed():
            state = c.GREEN if (s == state and s != c.GREEN) else s
            print("state:", c.STATE_NAMES[state])
            show_leds()
            broadcast()
            last_sent = time.ticks_ms()

    if time.ticks_diff(time.ticks_ms(), last_sent) >= HEARTBEAT_MS:
        broadcast()
        last_sent = time.ticks_ms()

    time.sleep_ms(5)
