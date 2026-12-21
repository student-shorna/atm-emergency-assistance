import cv2
import numpy as np
from deepface import DeepFace
from collections import deque, Counter

# ================= SETTINGS =================
CAMERA_INDEX = 0
FRAME_WIDTH = 960
FRAME_HEIGHT = 720

ANALYZE_EVERY_N_FRAMES = 5
SMOOTHING_WINDOW = 7
CONFIDENCE_THRESHOLD = 35.0

EMOTIONS = ["happy", "sad", "neutral", "surprise", "angry", "fear", "disgust"]

# ================= CAMERA =================
cap = cv2.VideoCapture(CAMERA_INDEX)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

if not cap.isOpened():
    print("Error: Camera could not open.")
    exit()

print("Emotion Detection Started")
print("Press 'q' to quit")

# ================= VARIABLES =================
frame_count = 0
recent_emotions = deque(maxlen=SMOOTHING_WINDOW)

current_emotion = "Detecting..."
current_confidence = 0.0
emotion_scores = {emotion: 0.0 for emotion in EMOTIONS}

# ================= MAIN LOOP =================
while True:
    ret, frame = cap.read()

    if not ret:
        print("Error: Could not read frame.")
        break

    frame = cv2.flip(frame, 1)
    frame_count += 1

    # Analyze every few frames for smoother and faster performance
    if frame_count % ANALYZE_EVERY_N_FRAMES == 0:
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

            # Update emotion scores
            for emotion in EMOTIONS:
                emotion_scores[emotion] = float(scores.get(emotion, 0.0))

            # Use only confident prediction
            if confidence >= CONFIDENCE_THRESHOLD:
                recent_emotions.append(dominant)

                # Majority voting for stable result
                most_common = Counter(recent_emotions).most_common(1)
                if most_common:
                    current_emotion = most_common[0][0]
                    current_confidence = confidence

        except Exception:
            pass

    # ================= DISPLAY CAMERA OUTPUT =================
    cv2.putText(
        frame,
        f"Emotion: {current_emotion.upper()} ({current_confidence:.1f}%)",
        (30, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (0, 255, 0),
        2
    )

    cv2.putText(
        frame,
        "Press Q to quit",
        (30, 90),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    # ================= GRAPH PANEL =================
    graph_width = 420
    graph_panel = np.ones((frame.shape[0], graph_width, 3), dtype=np.uint8) * 245

    cv2.putText(
        graph_panel,
        "Emotion Confidence",
        (60, 45),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (0, 0, 0),
        2
    )

    start_y = 100
    bar_height = 30
    gap = 28
    max_bar_width = 220

    for i, emotion in enumerate(EMOTIONS):
        score = emotion_scores[emotion]
        y = start_y + i * (bar_height + gap)

        # Emotion name
        cv2.putText(
            graph_panel,
            emotion.capitalize(),
            (20, y + 23),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 0, 0),
            2
        )

        # Bar background
        cv2.rectangle(
            graph_panel,
            (140, y),
            (140 + max_bar_width, y + bar_height),
            (200, 200, 200),
            2
        )

        # Filled bar
        fill_width = int((score / 100) * max_bar_width)

        if emotion == current_emotion:
            color = (0, 180, 0)
        else:
            color = (100, 100, 100)

        cv2.rectangle(
            graph_panel,
            (140, y),
            (140 + fill_width, y + bar_height),
            color,
            -1
        )

        # Percentage
        cv2.putText(
            graph_panel,
            f"{score:.1f}%",
            (140 + max_bar_width + 10, y + 23),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 0, 0),
            2
        )

    # Combine webcam and graph
    combined = np.hstack((frame, graph_panel))

    cv2.imshow("Edge-Based Real-Time Emotion Detection System", combined)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# ================= CLEANUP =================
cap.release()
cv2.destroyAllWindows()