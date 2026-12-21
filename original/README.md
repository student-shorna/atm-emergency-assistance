# Recovered original source files

These six Python files were recovered from the student's local course-project folder. They are preserved as supplied, including Windows line endings, and represent different stages of development. They are not the maintained entry point of this repository.

| File | Observed purpose |
|---|---|
| `stable_emotion_demo.py` | Latest file in the recovered ZIP (June 19, 2026); DeepFace label smoothing, Arduino serial LED commands, Windows beep, keyboard-driven simulated alerts. |
| `emergency_demo.py` | Experimental webcam hand gestures, expression labels and optional Arduino communication. |
| `gesture_test.py` | MediaPipe hand landmark visualization experiment. |
| `atm_demo.py` | Early webcam expression-label experiment; its control/display loop needs correction. |
| `emotion.py` | Earlier cropped-face model-label display and confidence bars. |
| `final.py` | Earlier seven-label webcam demonstration with score bars and rolling predictions. |

The original alert messages are demonstrations, even when their wording sounds like a real police or bank notification. There is no network call to emergency services or financial institutions. The archive has not been freshly run with a physical camera or Arduino. Use the maintained `src/main.py` for the portfolio demo. The separate gesture-based screen-control project is not evidenced by these six files; the archived gesture scripts do not implement desktop screen control.

The [recovered original Arduino sketch](../arduino/sketch_jun19a/sketch_jun19a.ino) is preserved separately in `arduino/`. Its serial commands match the latest recovered Python demo.

If exploring the archived scripts, use a separate environment and see `../requirements-legacy.txt`. Their exact original dependency versions are unknown; MediaPipe's historical `solutions` API may require a compatible older release.
