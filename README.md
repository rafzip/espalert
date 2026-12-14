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

**Button board**: green (6 / LED 7), yellow (3 / LED 2), red (23 / LED 22).
Only one is lit at a time. Pressing yellow or red selects it, and pressing the
lit yellow or red again goes back to green. The state is sent on every change
and repeated every second.

**LED boards**: GlowBit matrix on pin 1.

| State          | Matrix                                            |
|----------------|---------------------------------------------------|
| green          | one dim green pixel (top-left), or a slow rainbow if `GREEN_RAINBOW = True` |
| yellow         | whole matrix slowly breathes amber                |
| red            | fast red rings pulse out from the centre          |
| no signal (5 s)| dim blue pixel blinks (bottom-left)               |

Buttons are wired between the GPIO and GND; the internal pull-ups are used.

## Flashing

```sh
uv run espalert --button --port COM5
uv run espalert --led --port COM6
```

Each subfolder of `firmware/` that has a `main.py` gets a flag with the folder's
name. The script copies the shared `.py` files at the top of `firmware/` and the
`.py` files in that folder, then resets the board. Leave out `--port` to let
mpremote find the board, and add `--no-reset` to skip the reset. Run the LED
command once for each LED board.

## Tuning (`firmware/led/main.py`)

- `WIDTH` / `HEIGHT`: matrix size (default 8x8).
- `SERPENTINE`: set it if odd rows appear mirrored.
- `BRIGHTNESS`: cap for alert patterns. `DIM`: level for the indicator pixels.
- `GREEN_RAINBOW`: `True` for a rainbow on green, `False` for the single dim pixel.
  `RAINBOW_BRIGHTNESS` and `RAINBOW_PERIOD_MS` adjust it.
- `YELLOW_PERIOD_MS` and `RED_STEP_MS`: pattern speed.
