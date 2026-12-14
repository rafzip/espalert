# ESPalert - LED board (same file on all four boards).
# GlowBit matrix on pin 1.
#
#   green  -> one dim green pixel (idle), or a slow rainbow if GREEN_RAINBOW
#   yellow -> slow amber "breathing" across the whole matrix
#   red    -> fast red rings pulsing outward from the centre
#   no signal from button board for LINK_TIMEOUT_MS -> blinking dim blue pixel

import math
import time
import neopixel
from machine import Pin
import common as c

# --- Matrix setup -------------------------------------------------------
LED_PIN = 1
WIDTH = 8
HEIGHT = 8
SERPENTINE = False     # set True if every other row runs backwards

BRIGHTNESS = 0.3       # cap for alert patterns (0-1); GlowBits are very bright
DIM = 6                # 0-255 level for single indicator pixels
FRAME_MS = 20

GREEN_RAINBOW = True  # True: slow rainbow on green; False: one dim green pixel
RAINBOW_BRIGHTNESS = 0.5  # 0-1, separate from BRIGHTNESS
RAINBOW_PERIOD_MS = 8000

YELLOW_PERIOD_MS = 2500
RED_STEP_MS = 120

LINK_TIMEOUT_MS = 5000

COLOURS = {c.GREEN: (0, 255, 0), c.YELLOW: (255, 150, 0), c.RED: (255, 0, 0)}
LINK_COLOUR = (0, 0, 255)


def idx(x, y):
    if SERPENTINE and y & 1:
        x = WIDTH - 1 - x
    return y * WIDTH + x


STATUS_PX = idx(0, 0)
LINK_PX = idx(0, HEIGHT - 1)

N = WIDTH * HEIGHT
np = neopixel.NeoPixel(Pin(LED_PIN), N)

# Ring number of each pixel (0 = centre) for the red pattern.
cx, cy = (WIDTH - 1) / 2, (HEIGHT - 1) / 2
RING = [0] * N
for y in range(HEIGHT):
    for x in range(WIDTH):
        RING[idx(x, y)] = int(max(abs(x - cx), abs(y - cy)))
N_RINGS = max(RING) + 1


def level(col, k):
    k *= BRIGHTNESS
    return (int(col[0] * k), int(col[1] * k), int(col[2] * k))


def dim(col):
    return (col[0] * DIM // 255, col[1] * DIM // 255, col[2] * DIM // 255)


def wheel(h):
    """Colour for hue h (0-255), scaled to RAINBOW_BRIGHTNESS."""
    h &= 255
    if h < 85:
        col = (255 - h * 3, h * 3, 0)
    elif h < 170:
        h -= 85
        col = (0, 255 - h * 3, h * 3)
    else:
        h -= 170
        col = (h * 3, 0, 255 - h * 3)
    return tuple(int(v * RAINBOW_BRIGHTNESS) for v in col)


def draw_rainbow(t):
    base = (t % RAINBOW_PERIOD_MS) * 256 // RAINBOW_PERIOD_MS
    diagonals = WIDTH + HEIGHT - 1
    shades = [wheel(base + d * 256 // diagonals) for d in range(diagonals)]
    for y in range(HEIGHT):
        for x in range(WIDTH):
            np[idx(x, y)] = shades[x + y]


def draw_yellow(t):
    k = 0.15 + 0.85 * (0.5 - 0.5 * math.cos(2 * math.pi * (t % YELLOW_PERIOD_MS) / YELLOW_PERIOD_MS))
    np.fill(level(COLOURS[c.YELLOW], k))


def draw_red(t):
    front = (t // RED_STEP_MS) % N_RINGS
    shades = [level(COLOURS[c.RED], 0.08)] * N_RINGS
    shades[front] = level(COLOURS[c.RED], 1.0)
    if front > 0:
        shades[front - 1] = level(COLOURS[c.RED], 0.3)
    for i in range(N):
        np[i] = shades[RING[i]]


def render(t, state, linked):
    np.fill((0, 0, 0))
    if state == c.GREEN:
        if GREEN_RAINBOW:
            draw_rainbow(t)
        else:
            np[STATUS_PX] = dim(COLOURS[state])
    elif state == c.YELLOW:
        draw_yellow(t)
    else:
        draw_red(t)
    if not linked and (t // 1000) & 1:
        np[LINK_PX] = dim(LINK_COLOUR)
    np.write()


e = c.espnow_init()
button_mac = c.mac_bytes(c.BUTTON_MAC)

state = c.GREEN
last_rx = None
print("led board ready")

while True:
    now = time.ticks_ms()

    # Drain all waiting packets; the latest one wins.
    while True:
        host, msg = e.recv(0)
        if not msg:
            break
        if host != button_mac:
            continue
        new = c.decode(msg)
        if new is None:
            continue
        last_rx = now
        if new != state:
            print("state:", c.STATE_NAMES[new])
            state = new

    linked = last_rx is not None and time.ticks_diff(now, last_rx) < LINK_TIMEOUT_MS
    render(now, state, linked)
    time.sleep_ms(FRAME_MS)
