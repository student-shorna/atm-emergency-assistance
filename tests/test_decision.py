import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from decision import EmotionWindow, UNKNOWN

class DecisionTests(unittest.TestCase):
    def test_warmup(self):
        w = EmotionWindow()
        for _ in range(4):
            self.assertEqual(w.update("neutral", 95), (None, UNKNOWN))

    def test_category_mapping(self):
        for label, command in (("neutral", "G"), ("happy", "G"), ("sad", "Y"), ("fear", "R"), ("angry", "R")):
            with self.subTest(label=label):
                w = EmotionWindow()
                for _ in range(5):
                    result, indicator = w.update(label, 90)
                self.assertEqual(result, label)
                self.assertEqual(indicator.command, command)

    def test_low_score_invalidates_previous_result(self):
        w = EmotionWindow()
        for _ in range(5):
            w.update("fear", 90)
        self.assertEqual(w.update("fear", 20), (None, UNKNOWN))
        self.assertEqual(len(w.history), 0)

    def test_unknown_label(self):
        self.assertEqual(EmotionWindow().update("surprise", 90), (None, UNKNOWN))

    def test_no_majority(self):
        w = EmotionWindow()
        for label in ["sad", "neutral", "fear", "sad", "neutral"]:
            result = w.update(label, 90)
        self.assertEqual(result, (None, UNKNOWN))

    def test_reset(self):
        w = EmotionWindow()
        for _ in range(5):
            w.update("happy", 90)
        w.reset()
        self.assertEqual(len(w.history), 0)

if __name__ == "__main__":
    unittest.main()
