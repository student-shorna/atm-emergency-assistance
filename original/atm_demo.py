import cv2
from deepface import DeepFace

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
status = "SYSTEM NORMAL"

while True:

    ret, frame = cap.read()

    if not ret:
        break

    try:
        result = DeepFace.analyze(
            frame,
            actions=['emotion'],
            enforce_detection=False,
            silent=True
        )

        if isinstance(result, list):
            emotion = result[0]['dominant_emotion']
        else:
            emotion = result['dominant_emotion']

        cv2.putText(
            frame,
            f"Emotion: {emotion}",
            (30,50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0,255,0),
            2
        )

    except Exception as e:
        print(e)

    # Default status
if 'status' not in locals():
    status = "SYSTEM NORMAL"

# Show status on screen
cv2.putText(
    frame,
    status,
    (30, 100),
    cv2.FONT_HERSHEY_SIMPLEX,
    0.8,
    (0, 0, 255),
    2
)

cv2.imshow("Emotion Detection", frame)

key = cv2.waitKey(1) & 0xFF



cap.release()
cv2.destroyAllWindows()