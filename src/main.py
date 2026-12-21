"""Educational webcam-to-Arduino expression-label demo.

Adapted from the recovered course-project source. No real security decisions
are made: LED colors are demonstrations, not evidence of a person's safety.
"""
import argparse
import os
import time
from decision import EmotionWindow, UNKNOWN, INDICATORS


def simulate():
    """Run deterministic synthetic labels without a webcam or hardware."""
    window = EmotionWindow()
    for label in ("neutral", "sad", "fear"):
        window.reset()
        for _ in range(5):
            result, state = window.update(label, 90.0)
        print(f"Simulated label: {result}; demo indicator: {state.label}; serial command: {state.command}")
    window.reset()
    print(f"Demo reset: {UNKNOWN.command}")


def run(args):
    import cv2
    from deepface import DeepFace
    arduino = None
    cap = None
    window = EmotionWindow()
    current_label = None
    state = UNKNOWN
    last_command = None
    last_sound = 0.0
    manual_demo = False
    try:
        if args.serial_port:
            import serial
            arduino = serial.Serial(args.serial_port, 9600, timeout=1)
            time.sleep(2)
        cap = cv2.VideoCapture(args.camera, cv2.CAP_DSHOW) if os.name == "nt" else cv2.VideoCapture(args.camera)
        if not cap.isOpened():
            raise RuntimeError("Camera could not open. Check camera permissions and index.")
        frame_count = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)
            frame_count += 1
            if frame_count % 12 == 0:
                try:
                    result = DeepFace.analyze(frame, actions=["emotion"], detector_backend="opencv",
                                              enforce_detection=True, silent=True)
                    faces = result if isinstance(result, list) else [result]
                    if len(faces) != 1:
                        raise ValueError("Exactly one detected face is required for this demo.")
                    data = faces[0]
                    label = str(data["dominant_emotion"]).lower()
                    current_label, state = window.update(label, float(data["emotion"][label]))
                except Exception as exc:
                    window.reset()
                    current_label, state = None, UNKNOWN
                    print(f"Analysis unavailable: {exc}")
            displayed_state = INDICATORS["fear"] if manual_demo else state
            if displayed_state.command != last_command:
                if arduino is not None:
                    arduino.write(displayed_state.command.encode("ascii"))
                last_command = displayed_state.command
            if args.sound and os.name == "nt" and displayed_state.command == "R":
                now = time.monotonic()
                if now - last_sound >= 5:
                    import winsound
                    winsound.MessageBeep(winsound.MB_ICONHAND)
                    last_sound = now
            cv2.rectangle(frame, (0, 0), (frame.shape[1], 130), (20, 20, 20), -1)
            cv2.putText(frame, f"Model label: {current_label or 'Unclassified'}", (20, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, .7, (255, 255, 255), 2)
            cv2.putText(frame, state.label, (20, 70), cv2.FONT_HERSHEY_SIMPLEX, .65, state.color, 2)
            cv2.putText(frame, "Demo only | E: red | C/R: reset | Q: quit", (20, 110),
                        cv2.FONT_HERSHEY_SIMPLEX, .55, (255, 255, 255), 1)
            cv2.imshow("ATM Emergency Assistance - Course Prototype", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("e"):
                manual_demo = True
            elif key in (ord("c"), ord("r")):
                manual_demo = False
                window.reset()
                current_label, state = None, UNKNOWN
            elif key == ord("q"):
                break
    finally:
        if arduino is not None:
            try:
                arduino.write(b"O")
            finally:
                arduino.close()
        if cap is not None:
            cap.release()
        cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--simulate", action="store_true", help="Use synthetic labels only; no hardware or dependencies.")
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--serial-port", help="Arduino port, e.g. COM3. Omit for camera-only demo.")
    parser.add_argument("--sound", action="store_true", help="Enable a local Windows alert sound for red demo state.")
    args = parser.parse_args()
    if args.simulate:
        simulate()
    else:
        run(args)


if __name__ == "__main__":
    main()
