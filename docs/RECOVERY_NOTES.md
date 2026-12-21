# Project recovery and scope

## Recovered source

The uploaded archive `Original_ATM_Project.zip` contains six original Python files from the student's local course-project directory. The files in `original/` are preserved without edits. Their reported modification dates range from April 24 to June 19, 2026. The latest file is `stable_emotion_demo.py`, although only the student can confirm which version was presented.

The original demonstrated a webcam/OpenCV/DeepFace model-label pipeline, rolling prediction history, G/Y/R LED commands sent at 9600 baud, Windows beeps, and keyboard-controlled simulated alerts. Earlier files display confidence bars. The separate `emergency_demo.py` and `gesture_test.py` use MediaPipe hand landmarks, but a completed desktop screen-control implementation is not present.

The original Arduino sketch, `sketch_jun19a.ino`, was recovered separately from the student's Arduino sketchbook. It is archived without edits in `arduino/sketch_jun19a/`. Its 9600-baud serial protocol matches the Python demo, and its original pin mapping is red D8, yellow D9, green D10. Receiving any other character clears all LEDs. The student reports connecting the Arduino to a laptop during the course, but no physical test record was supplied.

## Maintained portfolio version

- Reorganized webcam and decision logic into testable modules.
- Added hardware-free synthetic demonstration and unit tests.
- Preserved the original Arduino sketch and retained a separate compatible reconstructed reference sketch with a different pin mapping.
- Added an explicit unknown state, clears stale history when analysis is unavailable, and turns all indicators off when no stable classification exists.
- Made the serial port and Windows sound optional and kept keyboard-based manual demo controls.
- Removed misleading real-world notification language from the maintained interface. Historical messages in the original code are only simulated.
- Preserved academic team attribution; excluded student IDs and the original report PDF from the public repository.

## Verification and remaining limitations

All six archived scripts and maintained Python files passed Python syntax compilation; the pure decision logic was exercised with automated tests and synthetic labels. Hardware and computer-vision dependencies were not executed here. The recovered original Arduino command logic was checked with a simulated serial and GPIO interface, not an Arduino board-specific compiler or physical device. Actual hardware wiring, exact dependency versions, the separate screen-control project and physical test records remain unverified or unavailable. The public portfolio version is a cleaned-up adaptation; it is not a claim of hardware certification or real ATM emergency detection.

The course demo makes no bank, police, SMS or network notifications. Do not deploy it to monitor real ATM users or make decisions about individuals.
