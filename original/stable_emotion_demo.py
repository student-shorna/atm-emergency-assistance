import cv2
import serial
import time
import winsound
from deepface import DeepFace
from collections import deque, Counter

# ================= Arduino Connection =================
arduino = serial.Serial("COM3", 9600)
time.sleep(2)

# ================= Camera =================
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("Camera could not open")
    exit()

# ================= Variables =================
recent_emotions = deque(maxlen=12)

frame_count = 0
current_emotion = "Detecting..."
current_confidence = 0.0

status = "SYSTEM NORMAL"
color = (0, 255, 0)
last_signal = ""
manual_emergency = False
last_beep_time = 0


def send_led(signal):
    global last_signal
    if signal != last_signal:
        arduino.write(signal.encode())
        last_signal = signal


while True:
    ret, frame = cap.read()

    if not ret:
        break

    frame = cv2.flip(frame, 1)
    frame_count += 1

    # ========== Emotion Detection ==========
    if frame_count % 12 == 0:
        try:
            result = DeepFace.analyze(
                frame,
                actions=["emotion"],
                detector_backend="opencv",
                enforce_detection=False,
                silent=True
            )

            data = result[0] if isinstance(result, list) else result
            dominant = data["dominant_emotion"]
            scores = data["emotion"]
            confidence = float(scores[dominant])

            if confidence >= 40:
                recent_emotions.append(dominant)

            if len(recent_emotions) >= 5:
                current_emotion = Counter(recent_emotions).most_common(1)[0][0]
                current_confidence = confidence

        except Exception:
            pass

    # ========== Decision Engine ==========
    if manual_emergency:
        status = "EMERGENCY ALERT - POLICE NOTIFIED"
        color = (0, 0, 255)
        signal = "R"

    elif current_emotion in ["fear", "angry"]:
        status = "EMERGENCY ALERT - POLICE NOTIFIED"
        color = (0, 0, 255)
        signal = "R"

    elif current_emotion == "sad":
        status = "CALLING BANK ASSISTANT"
        color = (0, 255, 255)
        signal = "Y"

    else:
        status = "SYSTEM NORMAL"
        color = (0, 255, 0)
        signal = "G"

    send_led(signal)

    # ========== Laptop Alarm ==========
    if "EMERGENCY" in status:
        now = time.time()
        if now - last_beep_time > 1.5:
            winsound.Beep(1000, 400)
            last_beep_time = now

    # ========== UI ==========
    cv2.rectangle(frame, (0, 0), (frame.shape[1], 180), (20, 20, 20), -1)

    cv2.putText(frame, "EDGE-BASED ATM EMERGENCY ASSISTANCE SYSTEM",
                (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                (255, 255, 255), 2)

    cv2.putText(frame, f"Emotion: {current_emotion.upper()} ({current_confidence:.1f}%)",
                (20, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.75,
                (0, 255, 0), 2)

    cv2.putText(frame, f"Status: {status}",
                (20, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.75,
                color, 2)

    cv2.putText(frame, "E=Emergency Gesture | C=Cancel | R=Resolved | Q=Quit",
                (20, 160), cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                (255, 255, 255), 2)

    # Emergency red border + alert text
    if "EMERGENCY" in status:
        if frame_count % 20 < 10:
            cv2.rectangle(frame, (0, 0), (frame.shape[1], frame.shape[0]),
                          (0, 0, 255), 20)

        cv2.putText(frame, "!!! POLICE ALERT SIMULATED !!!",
                    (40, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.1,
                    (0, 0, 255), 4)

    if "CALLING" in status:
        cv2.putText(frame, "BANK ASSISTANT REQUESTED",
                    (40, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.0,
                    (0, 255, 255), 3)

    cv2.imshow("ATM Emergency Alert Demo", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord("e"):
        manual_emergency = True
        send_led("R")

    elif key == ord("c"):
        manual_emergency = False
        send_led("G")

    elif key == ord("r"):
        manual_emergency = False
        status = "ALERT RESOLVED"
        send_led("G")

    elif key == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
arduino.close()