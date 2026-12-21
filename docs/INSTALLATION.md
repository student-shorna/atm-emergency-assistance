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
Use an Arduino UNO, USB cable, LEDs, three 220-ohm resistors, breadboard and jumper wires. The recovered original sketch defines these pins:

| LED | Original sketch pin |
|---|---|
| Red | D8 |
| Yellow | D9 |
| Green | D10 |

With power disconnected, connect LED anodes via resistors to the original sketch pins and connect cathodes to GND. Check actual wiring before powering; this pin mapping was recovered from code, not a verified wiring photograph.

Open and upload [the original sketch](../arduino/sketch_jun19a/sketch_jun19a.ino) through Arduino IDE. Close its serial monitor before running Python. Find the correct port in Device Manager and run `python src/main.py --serial-port COM3`, replacing COM3 as necessary. Both sketches use 9600 baud and accept R, Y and G. The original clears all three LEDs on any other character, including O. Do not treat either sketch as a fail-safe device.

Alternatively, the [reconstructed reference sketch](../arduino/atm_led_alert.ino) uses green D2, yellow D3 and red D4. Use the pins corresponding to whichever sketch you upload; the two pin mappings are different.

Use only in a controlled educational setting, with consent. Hardware operation and model setup must be tested locally.
