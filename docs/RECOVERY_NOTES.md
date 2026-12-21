# Project recovery and scope

## Recovered source

The uploaded archive `Original_ATM_Project.zip` contains six original Python files from the student's local course-project directory. The files in `original/` are preserved without edits. Their reported modification dates range from April 24 to June 19, 2026. The latest file is `stable_emotion_demo.py`, although only the student can confirm which version was presented.

The original demonstrated a webcam/OpenCV/DeepFace model-label pipeline, rolling prediction history, G/Y/R LED commands sent at 9600 baud, Windows beeps, and keyboard-controlled simulated alerts. Earlier files display confidence bars. The separate `emergency_demo.py` and `gesture_test.py` use MediaPipe hand landmarks, but a completed desktop screen-control implementation is not present.

## Maintained portfolio version

- Reorganized webcam and decision logic into testable modules.
- Added hardware-free synthetic demonstration and unit tests.
- Added a compatible reference Arduino sketch; it is not the original sketch.
- Added an explicit unknown state, clears stale history when analysis is unavailable, and turns all indicators off when no stable classification exists.
- Made the serial port and Windows sound optional and kept keyboard-based manual demo controls.
- Removed misleading real-world notification language from the maintained interface. Historical messages in the original code are only simulated.
- Preserved academic team attribution; excluded student IDs and the original report PDF from the public repository.

## Verification and remaining limitations

All six archived scripts and maintained Python files passed Python syntax compilation; the pure decision logic was exercised with automated tests and synthetic labels. Hardware and computer-vision dependencies were not executed here. The original Arduino source, hardware wiring, exact dependency versions, separate screen-control project and physical test records are still missing. The public portfolio version is a cleaned-up adaptation; it is not a claim of hardware certification or real ATM emergency detection.

The course demo makes no bank, police, SMS or network notifications. Do not deploy it to monitor real ATM users or make decisions about individuals.
