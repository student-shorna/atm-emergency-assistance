# Installation

## Simulation only
Use Python 3.10 or later; the simulation and unit tests need only the standard library.

```bash
python src/main.py --simulate
python -m unittest discover -s tests -v
```

## Webcam demonstration
Create an isolated environment and install the direct dependencies:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/main.py
```

DeepFace may download model weights on the first run. Exact original dependency versions are unavailable. Camera index can be changed with `--camera 1`.

## Optional Arduino demonstration
Use an Arduino UNO, USB cable, LEDs, three 220-ohm resistors, breadboard and jumper wires. With power disconnected, connect LED anodes via resistors to the reference sketch pins (green D2, yellow D3, red D4) and connect cathodes to GND. Check actual wiring before powering; these are reconstructed defaults.

Upload `arduino/atm_led_alert.ino` through Arduino IDE. Close its serial monitor before running Python. Find the correct port in Device Manager and run `python src/main.py --serial-port COM3`, replacing COM3 as necessary. On exit, the new reference sketch supports command O to turn all indicators off. Do not treat it as a fail-safe device.

Use only in a controlled educational setting, with consent. Hardware operation and model setup must be tested locally.
