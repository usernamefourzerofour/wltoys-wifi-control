# WLtoys Wi-Fi Control

Python control project for the WLtoys 6407 Wi-Fi car.

## Features

- Connects to the car and keeps the control session alive
- Sends steering and throttle commands
- Supports steering trim
- Supports throttle trim offset
- Supports steering and throttle limit scaling in the desktop controller
- Prints the RTSP video feed URL

## Not supported

- Gyro trim is not supported
- Light on/off control is not supported

## Project structure

```text
wltoys-wifi-control/
├── main.py
├── requirements.txt
├── README.md
├── LICENSE
└── wltoys_wifi_control/
    ├── __init__.py
    ├── protocol.py
    └── keyboard_controller.py
```

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

## Default connection

- Car IP: `172.16.11.1`
- Control port: `23458`
- Session port: `23459`
- RTSP video: `rtsp://172.16.11.1/live/ch00_1`

## Keyboard controls

### Car functions

- `Up / Down` = throttle
- `Left / Right` = steering
- `T / G` = steering trim right / left
- `I / K` = throttle trim up / down

### Software helpers

- `R / F` = steering limit up / down
- `E / D` = throttle limit up / down

### Other

- `X` = print current state
- `Q` = quit

## Notes

`protocol.py` is the low-level car communication layer.

`keyboard_controller.py` is the desktop input layer and contains the keyboard mapping and software-side helpers.

This makes it easier to reuse the protocol layer later in a GUI, a gamepad controller, or an AI driver.
