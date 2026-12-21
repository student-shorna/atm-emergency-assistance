# Edge-Based ATM Emergency Assistance — course prototype

An academic proof of concept exploring a local computer-vision pipeline: webcam input, DeepFace facial-expression labels, rule-based demo indicators and USB serial communication to an Arduino UNO. It demonstrates an edge-computing architecture; it is **not** a real ATM security, surveillance or emergency-detection product.

**Academic team:** Shorna Sumya Akter and Priya Puja Saha, Sejong University, Intelligent Edge System course.

## Overview

```mermaid
flowchart TD
    A[Webcam] --> B[OpenCV capture]
    B --> C[DeepFace emotion-label estimation]
    C --> D[Recent-label window]
    D --> E[Demo indicator mapping]
    E --> F[USB serial]
    F --> G[Arduino UNO LEDs]
```

| Model label | Demo indicator | Serial command |
|---|---|---|
| Happy / neutral | Green | G |
| Sad | Yellow | Y |
| Fear / angry | Red | R |
| Uncertain / unclassified | All LEDs off | O |

## Quick start

Run the deterministic simulation without installing computer-vision libraries or connecting hardware:

```bash
python src/main.py --simulate
python -m unittest discover -s tests -v
```

For the optional webcam or Arduino demo, use Python 3.10 in a virtual environment:

```bash
python -m pip install -r requirements.txt
python src/main.py
# Windows hardware demo after verifying the Arduino sketch and COM port:
python src/main.py --serial-port COM3
```

A local alert sound can be enabled on Windows using `--sound`. Press **E** to demonstrate a manual red indicator, **C** to clear the manual override and reset model-label history, or **Q** to exit the webcam window. See [installation and hardware setup](docs/INSTALLATION.md).

## Technologies

Python, OpenCV, DeepFace, PySerial, Arduino C++ and serial communication.

## Original project and validation

The course-project source was recovered from the student's laptop in December 2026. All six original Python files are preserved in [original/](original/README.md).

- `stable_emotion_demo.py` is the latest file by modification time in the recovered archive and implements webcam model labels, rolling prediction history, G/Y/R LED commands, manual simulated alerts and a Windows beep.
- `emergency_demo.py` and `gesture_test.py` contain experimental MediaPipe hand tracking and gesture logic. These are retained as experiments; the separate gesture-based desktop screen-control project has not been recovered.
- The maintained portfolio version adapts the webcam-to-LED demo, adds hardware-free simulation, an explicit unknown state and automated decision-logic tests.
- The original Arduino sketch and physical test evidence remain unavailable. The reference Arduino sketch is reconstructed from the documented serial protocol.
- All six recovered Python files were checked for syntax; the maintained decision logic was tested without hardware. Webcam, model and Arduino integration have not been freshly validated in this environment.

## Privacy and limitations

Facial-expression model labels cannot establish a person's emotions, distress, danger or intent. The green, yellow and red outputs are arbitrary course-demo mappings, not security judgments. Run only with a consenting participant; this code does not store images, contact emergency services, block transactions or notify banks. Do not use it to monitor real ATM users or make decisions about individuals.

## Repository structure

```
src/         Python webcam demo, simulation and decision logic
arduino/     Reference LED receiver sketch
tests/       Hardware-independent tests
docs/        Setup and project recovery notes
original/    Six unchanged course-project Python scripts
```

See [recovery notes](docs/RECOVERY_NOTES.md) for a transparent distinction between recovered material and portfolio improvements.
