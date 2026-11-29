# Working on WLtoys Wi-Fi Control

This Python project controls the WLtoys 6407 Wi-Fi car. `main.py` is the entry point, `wltoys_wifi_control/keyboard_controller.py` handles keyboard input and limits, and `wltoys_wifi_control/protocol.py` handles the connection and command encoding. See [README.md](README.md) for setup and key bindings.

Install dependencies in a virtual environment with `python -m pip install -r requirements.txt`. Check syntax offline with `python -m compileall -q main.py wltoys_wifi_control`. A live run can move the car. Use a controlled setup for hardware checks and keep the existing steering and throttle limits in mind.
