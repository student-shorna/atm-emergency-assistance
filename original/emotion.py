import cv2
import numpy as np
from deepface import DeepFace
from collections import deque, Counter

# ================= SETTINGS =================
CAMERA_INDEX = 0
FRAME_WIDTH = 960
FRAME_HEIGHT = 720

ANALYZE_EVERY_N_FRAMES = 8
SMOOTHING_WINDOW = 10
CHANGE_REQUIRED_COUNT = 4

EMOTIONS = ["neutral", "happy", "sad", "surprise", "fear"]

cap = cv2.VideoCapture(CAMERA_INDEX)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

if not cap.isOpened():
    print("Camera could not open.")
    exit()

print("Press q to quit.")

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

recent_predictions = deque(maxlen=SMOOTHING_WINDOW)
frame_count = 0

current_emotion = "Detecting..."
current_confidence = 0.0
emotion_scores = {emotion: 0.0 for emotion in EMOTIONS}


def convert_scores(raw_scores):
    # Take only 5 emotions. Angry/disgust are ignored, not merged strongly into neutral.
    scores = {
        "neutral": float(raw_scores.get("neutral", 0)),
        "happy": float(raw_scores.get("happy", 0)),
        "sad": float(raw_scores.get("sad", 0)),
        "surprise": float(raw_scores.get("surprise", 0)),
        "fear": float(raw_scores.get("fear", 0)),
    }

    total = sum(scores.values())
    if total > 0:
        for key in scores:
            scores[key] = (scores[key] / total) * 100

    return scores


def decide_emotion(scores):
    neutral = scores["neutral"]
    happy = scores["happy"]
    sad = scores["sad"]
    surprise = scores["surprise"]
    fear = scores["fear"]

    # Strong clear emotions first
    if happy >= 35:
        return "happy", happy

    if surprise >= 30:
        return "surprise", surprise

    if fear >= 35:
        return "fear", fear

    # Sad should not need too high threshold
    if sad >= 28 and sad >= neutral - 5:
        return "sad", sad

    # Neutral only if clearly dominant
    if neutral >= 40 and neutral >= sad + 8:
        return "neutral", neutral

    # Otherwise choose highest among 5 emotions
    best = max(scores, key=scores.get)
    return best, scores[best]


while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    display_frame = frame.copy()
    frame_count += 1

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=6,
        minSize=(120, 120)
    )

    if len(faces) > 0:
        faces = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)
        x, y, w, h = faces[0]

        cv2.rectangle(display_frame, (x, y), (x + w, y + h), (255, 0, 0), 2)

        margin_x = int(w * 0.20)
        margin_y = int(h * 0.20)

        x1 = max(0, x - margin_x)
        y1 = max(0, y - margin_y)
        x2 = min(frame.shape[1], x + w + margin_x)
        y2 = min(frame.shape[0], y + h + margin_y)

        face_roi = frame[y1:y2, x1:x2]

        if frame_count % ANALYZE_EVERY_N_FRAMES == 0:
            try:
                result = DeepFace.analyze(
                    face_roi,
                    actions=["emotion"],
                    detector_backend="skip",
                    enforce_detection=False,
                    silent=True
                )

                data = result[0] if isinstance(result, list) else result
                raw_scores = data["emotion"]

                emotion_scores = convert_scores(raw_scores)
                predicted_emotion, predicted_confidence = decide_emotion(emotion_scores)

                recent_predictions.append(predicted_emotion)

                most_common_emotion, count = Counter(recent_predictions).most_common(1)[0]

                if count >= CHANGE_REQUIRED_COUNT:
                    current_emotion = most_common_emotion
                    current_confidence = emotion_scores[current_emotion]

            except Exception:
                pass

        cv2.putText(
            display_frame,
            f"Emotion: {current_emotion.upper()} ({current_confidence:.1f}%)",
            (30, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (0, 255, 0),
            2
        )

        cv2.putText(
            display_frame,
            "Hold expression for 3 seconds",
            (30, 90),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 255),
            2
        )

    else:
        cv2.putText(
            display_frame,
            "No face detected",
            (30, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (0, 255, 255),
            2
        )

    # ================= GRAPH PANEL =================
    graph_width = 400
    graph_panel = np.ones((display_frame.shape[0], graph_width, 3), dtype=np.uint8) * 245

    cv2.putText(
        graph_panel,
        "Emotion Confidence",
        (45, 45),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 0, 0),
        2
    )

    start_y = 120
    bar_height = 32
    gap = 45
    max_bar_width = 200

    for i, emotion in enumerate(EMOTIONS):
        score = emotion_scores[emotion]
        y_pos = start_y + i * (bar_height + gap)

        cv2.putText(
            graph_panel,
            emotion.capitalize(),
            (20, y_pos + 24),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 0, 0),
            2
        )

        cv2.rectangle(
            graph_panel,
            (140, y_pos),
            (140 + max_bar_width, y_pos + bar_height),
            (190, 190, 190),
            2
        )

        fill_width = int((score / 100) * max_bar_width)
        color = (0, 180, 0) if emotion == current_emotion else (120, 120, 120)

        cv2.rectangle(
            graph_panel,
            (140, y_pos),
            (140 + fill_width, y_pos + bar_height),
            color,
            -1
        )

        cv2.putText(
            graph_panel,
            f"{score:.1f}%",
            (140 + max_bar_width + 10, y_pos + 24),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 0, 0),
            2
        )

    combined = np.hstack((display_frame, graph_panel))
    cv2.imshow("Edge-Based Real-Time Emotion Detection System", combined)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()