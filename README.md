# ESPalert

MicroPython alert system: one button board sets a green / yellow / red state,
and four LED boards with GlowBit matrices show it. The boards talk over ESP-NOW,
so no Wi-Fi network is needed.

```
firmware/
  common.py        shared config (MACs, channel, debounced Button) -> every board
  button/main.py   button board
  led/main.py      LED boards (same file on all four)
```

## Behaviour

**Button board**: green (6 / LED 7), yellow (2 / LED 3), red (22 / LED 23).
Only one is lit at a time. Pressing yellow or red selects it, and pressing the
lit yellow or red again goes back to green. The state is sent on every change
and repeated every second.

**LED boards**: GlowBit matrix on pin 1, mute button on pin 2.

| State          | Matrix                                            |
|----------------|---------------------------------------------------|
| green          | one dim green pixel (top-left)                    |
| yellow         | whole matrix slowly breathes amber                |
| red            | fast red rings pulse out from the centre          |
| muted          | pattern hidden: dim state-colour pixel (top-left) and dim white pixel (top-right) |
| no signal (5 s)| dim blue pixel blinks (bottom-left)               |

Mute only affects that one board. Set `AUTO_UNMUTE_ON_CHANGE = True` in
`led/main.py` if a new state should clear mute.

Buttons are wired between the GPIO and GND; the internal pull-ups are used.

## Flashing

```sh
uv run mpremote connect COM5 cp firmware/common.py :common.py + cp firmware/button/main.py :main.py + reset
uv run mpremote connect COM6 cp firmware/common.py :common.py + cp firmware/led/main.py :main.py + reset
```

Replace `COM5` and `COM6` with each board's port. Repeat the second line for each LED board.

## Tuning (`firmware/led/main.py`)

- `WIDTH` / `HEIGHT`: matrix size (default 8x8).
- `SERPENTINE`: set it if odd rows appear mirrored.
- `BRIGHTNESS`: cap for alert patterns. `DIM`: level for the indicator pixels.
- `YELLOW_PERIOD_MS` and `RED_STEP_MS`: pattern speed.
