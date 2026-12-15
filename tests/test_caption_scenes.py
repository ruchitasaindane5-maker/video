import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from caption_scenes import chunks, scene_cues  # noqa: E402
from make_video import caption_filter  # noqa: E402


class CaptionTests(unittest.TestCase):
    def test_chunking_preserves_words_without_orphan(self):
        text = "ऐसा एक बार नहीं, सात बार हुआ। उन्होंने गंगा को रोक लिया।"
        parts = chunks(text, 22)
        self.assertEqual(" ".join(parts), text)
        self.assertGreater(len(parts[-1]), 5)

    def test_timing_uses_400ms_between_speakers(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            a, b = p / "a.wav", p / "b.wav"
            sf.write(a, np.zeros(24000, dtype=np.float32), 24000)
            sf.write(b, np.zeros(88200, dtype=np.float32), 44100)
            cues = scene_cues({"audio": [str(a), str(b)],
                               "transcript": ["पहला वाक्य।", "रुको राजा।"],
                               "speakers": ["", "शांतनु"]}, 42)
            self.assertEqual(cues[0]["start"], 0)
            self.assertEqual(cues[0]["end"], 1.0)
            self.assertEqual(cues[1]["start"], 1.4)
            self.assertEqual(cues[1]["end"], 3.4)
            self.assertTrue(cues[1]["text"].startswith("शांतनु:"))

    def test_caption_filter_accepts_timed_or_legacy_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            legacy = caption_filter({"text": "एक राजा"}, 1, 1920, 1080, p, 3)
            self.assertIn("[ov]drawtext", legacy)
            self.assertIn("[v]", legacy)
            timed = caption_filter({"captions": [
                {"start": 0, "end": 1, "text": "पहला"},
                {"start": 1, "end": 2, "text": "दूसरा"},
            ]}, 2, 1920, 1080, p, 3)
            self.assertIn("gte(t,0.0000)*lt(t,1.0000)", timed)
            self.assertIn("[cap0]drawtext", timed)
            self.assertEqual((p / "caption-02-01.txt").read_text(encoding="utf-8"), "दूसरा")
            with self.assertRaises(ValueError):
                caption_filter({"captions": [
                    {"start": 0, "end": 2, "text": "पहला"},
                    {"start": 1, "end": 3, "text": "दूसरा"},
                ]}, 3, 1920, 1080, p, 3)

    def test_audio_and_transcript_counts_must_match(self):
        with self.assertRaises(ValueError):
            scene_cues({"audio": ["unused.wav"], "transcript": []}, 42)


if __name__ == "__main__":
    unittest.main()
