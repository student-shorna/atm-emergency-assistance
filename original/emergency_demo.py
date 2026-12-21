import cv2
import time
import mediapipe as mp
from deepface import DeepFace
from collections import deque, Counter

# ================= SETTINGS =================
CAMERA_INDEX = 0

USE_ARDUINO = False
ARDUINO_PORT = "COM3"
BAUD_RATE = 9600

EMOTION_CHECK_EVERY = 10
SMOOTHING_WINDOW = 7
GESTURE_HOLD_SECONDS = 2.0

# ================= OPTIONAL ARDUINO =================
arduino = None

if USE_ARDUINO:
    try:
        import serial
        arduino = serial.Serial(ARDUINO_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)
        print("Arduino connected")
    except Exception as e:
        arduino = None
        print("Arduino not connected:", e)

# ================= MEDIAPIPE =================
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# ================= CAMERA =================
cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("Camera could not open")
    exit()

# ================= VARIABLES =================
frame_count = 0
emotion_history = deque(maxlen=SMOOTHING_WINDOW)

current_emotion = "Detecting"
emotion_confidence = 0.0

current_gesture = "No Hand"
last_gesture = None
gesture_start_time = None

system_status = "SYSTEM NORMAL"
status_color = (0, 255, 0)

last_led_signal = None


# ================= FUNCTIONS =================
def send_led(signal):
    global last_led_signal

    if arduino is None:
        return

    if signal != last_led_signal:
        arduino.write(signal.encode())
        last_led_signal = signal


def set_status(status):
    global system_status, status_color

    system_status = status

    if status == "SYSTEM NORMAL":
        status_color = (0, 255, 0)
        send_led("G")

    elif status == "CALLING ASSISTANT":
        status_color = (0, 255, 255)
        send_led("Y")

    elif status == "EMERGENCY ALERT":
        status_color = (0, 0, 255)
        send_led("R")

    elif status == "ALERT RESOLVED":
        status_color = (255, 255, 0)
        send_led("G")


def fingers_up(hand_landmarks):
    fingers = []

    # Thumb
    if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
        fingers.append(1)
    else:
        fingers.append(0)

    # Index, middle, ring, pinky
    for tip in [8, 12, 16, 20]:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers


def detect_gesture(fingers):
    if fingers == [1, 1, 1, 1, 1]:
        return "Open Palm"

    if fingers == [0, 0, 0, 0, 0]:
        return "Fist"

    if fingers == [0, 1, 1, 0, 0]:
        return "Peace"

    if fingers == [1, 0, 0, 0, 0]:
        return "Thumbs Up"

    return "Unknown"


def update_gesture_action(gesture):
    global last_gesture, gesture_start_time

    now = time.time()

    if gesture != last_gesture:
        last_gesture = gesture
        gesture_start_time = now
        return

    if gesture_start_time is None:
        gesture_start_time = now
        return

    hold_time = now - gesture_start_time

    if hold_time < GESTURE_HOLD_SECONDS:
        return

    # Gesture actions after holding 2 seconds
    if gesture == "Open Palm":
        set_status("CALLING ASSISTANT")

    elif gesture == "Fist":
        # Emergency only becomes stronger if emotion is fear/sad/anxious
        if current_emotion.lower() in ["fear", "sad", "angry"]:
            set_status("EMERGENCY ALERT")
        else:
            set_status("EMERGENCY ALERT")

    elif gesture == "Thumbs Up":
        set_status("ALERT RESOLVED")

    elif gesture == "Peace":
        set_status("SYSTEM NORMAL")

    # reset so action doesn't repeat every frame
    gesture_start_time = now + 999


def detect_emotion(frame):
    global current_emotion, emotion_confidence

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

        emotion_history.append(dominant)

        most_common = Counter(emotion_history).most_common(1)
        if most_common:
            current_emotion = most_common[0][0]
            emotion_confidence = confidence

    except Exception:
        pass


# ================= MAIN LOOP =================
set_status("SYSTEM NORMAL")

while True:
    ret, frame = cap.read()

    if not ret:
        print("Could not read frame")
        break

    frame = cv2.flip(frame, 1)
    frame_count += 1

    # Emotion detection every few frames
    if frame_count % EMOTION_CHECK_EVERY == 0:
        detect_emotion(frame)

    # Gesture detection
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    hand_result = hands.process(rgb)

    current_gesture = "No Hand"

    if hand_result.multi_hand_landmarks:
        for hand_landmarks in hand_result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            fingers = fingers_up(hand_landmarks)
            current_gesture = detect_gesture(fingers)

            if current_gesture != "Unknown":
                update_gesture_action(current_gesture)

    # ================= DISPLAY UI =================
    cv2.rectangle(frame, (0, 0), (frame.shape[1], 160), (20, 20, 20), -1)

    cv2.putText(
        frame,
        f"Emotion: {current_emotion.upper()} ({emotion_confidence:.1f}%)",
        (30, 45),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    cv2.putText(
        frame,
        f"Gesture: {current_gesture}",
        (30, 85),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 0),
        2
    )

    cv2.putText(
        frame,
        f"Status: {system_status}",
        (30, 130),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        status_color,
        3
    )

    cv2.putText(
        frame,
        "Open Palm=Call Assistant | Fist=Emergency | Peace=Cancel | Thumbs Up=Resolved",
        (20, frame.shape[0] - 25),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 255),
        2
    )

    cv2.imshow("Edge-Based ATM Emergency Assistance Demo", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


cap.release()
cv2.destroyAllWindows()

if arduino:
    arduino.close()