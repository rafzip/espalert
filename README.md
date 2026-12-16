# espalert

## CAD model:
https://cad.onshape.com/documents/e141c098bee8f7dea0d351c4/w/8eb0ea86ec8f210aab70daca/e/af0ce89bb6bb624932ef9542. For best results, take the parts off the print bed while still hot.

## Parts List

### For Both
- [ESP32-C6 FireBeetle](https://core-electronics.com.au/firebeetle-2-esp32-c6-iot-development-board-supports-wi-fi-6-bluetooth-5-solar-powered.html)

### For LED Puck
- [DC Barrel Jack](https://core-electronics.com.au/breadboard-friendly-2-1mm-dc-barrel-jack.html)
- [8x8 GlowBit Matrix](https://core-electronics.com.au/glowbit-matrix-8x8.html)

### For Button Panel
- [3x Illuminated Pushbutton](https://core-electronics.com.au/catalogsearch/result/?q=16mm%20Illuminated%20Pushbutton%20Momentary)

## Wiring

### Diagram

![Wiring Diagram](wiring.png)

### Reference image

![Wiring Image](wiring.jpg)

## Installing to an ESP32

### 1. Install uv

Follow the [uv installation guide](https://docs.astral.sh/uv/getting-started/installation/),
then restart your terminal.

> **Windows:** you may also need the USB serial driver for your board (CP210x or
> CH340) if it does not show up as a COM port in Device Manager.

### 2. Clone the repo

```sh
git clone https://github.com/rafzip/espalert
cd espalert
```

### 3. Install Python dependencies

```sh
uv sync
```

### 4. Flash MicroPython

Download the MicroPython firmware from
[micropython.org](https://micropython.org/resources/firmware/ESP32_GENERIC_C6-20260824-v1.29.0.bin),
then erase the ESP:

```sh
uv run esptool erase_flash
```

Install the firmware.

macOS/Linux:

```sh
uv run esptool --baud 460800 write_flash 0 ~/Downloads/ESP32_GENERIC_C6-20260824-v1.29.0.bin
```

Windows (PowerShell):

```powershell
uv run esptool --baud 460800 write_flash 0 "$env:USERPROFILE\Downloads\ESP32_GENERIC_C6-20260824-v1.29.0.bin"
```

### 5. Register the ESP's MAC address

Find the MAC of the new ESP:

```sh
uv run mpremote exec "import network, ubinascii; wlan = network.WLAN(network.STA_IF); wlan.active(True); print(ubinascii.hexlify(wlan.config('mac'), ':').decode())"
```

Add the MAC to `firmware/common.py` under `LED_MACS`.

### 6. Flash espalert

Make sure only one ESP is plugged in so automatic port discovery works.

```sh
uv run espalert --button
```
or
```sh
uv run espalert --led
```


### Specifying the port

If auto-discovery fails, pass the port explicitly:

- **Windows:** `--port COM5` (check Device Manager under "Ports (COM & LPT)")
- **Linux:** `--port /dev/ttyUSB0`
- **macOS:** `--port /dev/cu.usbmodem101`

`esptool` and `mpremote` take a port the same way:

```sh
uv run esptool --port COM5 ...
uv run mpremote connect COM5 exec ...
```