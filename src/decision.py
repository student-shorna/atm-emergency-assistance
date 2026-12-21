"""Demo-only mapping of facial-expression labels to indicator states."""
from collections import Counter, deque
from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class Indicator:
    label: str
    command: str
    color: tuple

INDICATORS = {
    "happy": Indicator("GREEN DEMO", "G", (0, 255, 0)),
    "neutral": Indicator("GREEN DEMO", "G", (0, 255, 0)),
    "sad": Indicator("YELLOW DEMO", "Y", (0, 255, 255)),
    "fear": Indicator("RED DEMO", "R", (0, 0, 255)),
    "angry": Indicator("RED DEMO", "R", (0, 0, 255)),
}
UNKNOWN = Indicator("NO STABLE CLASSIFICATION", "O", (255, 255, 255))

class EmotionWindow:
    """Require multiple accepted observations before selecting a demo state."""
    def __init__(self, history=12, minimum=5, threshold=40.0):
        self.history = deque(maxlen=history)
        self.minimum = minimum
        self.threshold = threshold

    def reset(self):
        self.history.clear()

    def update(self, label, score):
        label = str(label).lower()
        if label not in INDICATORS or not isfinite(score) or not self.threshold <= score <= 100:
            self.reset()
            return None, UNKNOWN
        self.history.append(label)
        if len(self.history) < self.minimum:
            return None, UNKNOWN
        counts = Counter(self.history)
        label, count = counts.most_common(1)[0]
        if count * 2 <= len(self.history):
            return None, UNKNOWN
        return label, INDICATORS[label]
