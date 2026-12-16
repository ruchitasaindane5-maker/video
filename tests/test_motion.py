import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from make_video import FFMPEG, motion_expressions, partition_frames, render_scene  # noqa: E402


def frame(path, seconds, w=320, h=180):
    result = subprocess.run([FFMPEG, "-v", "error", "-ss", str(seconds), "-i", str(path),
                             "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                            capture_output=True, check=True)
    return np.frombuffer(result.stdout, dtype=np.uint8).reshape(h, w, 3)


class MotionTests(unittest.TestCase):
    def test_partition_preserves_every_frame(self):
        self.assertEqual(partition_frames(10, 3), [4, 3, 3])
        self.assertEqual(sum(partition_frames(1001, 7)), 1001)
        with self.assertRaises(ValueError):
            partition_frames(2, 3)

    def test_oscillating_motion_expression(self):
        zoom, x, y = motion_expressions({"continuous": True, "mode": "oscillate", "zoom": 0.12}, 180)
        self.assertIn("cos(", zoom)
        self.assertIn("on/180", zoom)
        self.assertIn("sin(", x)
        self.assertIn("cos(", y)
        with self.assertRaises(ValueError):
            motion_expressions({"continuous": True, "mode": "unknown"}, 180)

    def test_legacy_single_image_scene_still_renders(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            Image.new("RGB", (320, 180), "green").save(p / "green.png")
            sf.write(p / "voice.wav", np.zeros(2 * 24000, dtype=np.float32), 24000)
            scene = {"image": str(p / "green.png"), "audio": [str(p / "voice.wav")],
                     "text": "Legacy", "hold": 0}
            out, dur = render_scene(1, scene, 320, 180, 15, p, 20, "ultrafast")
            pixel = frame(out, dur / 2)[80, 160]
            self.assertGreater(int(pixel[1]), int(pixel[0]) + 60)

    def test_scene_keeps_last_rounded_video_frame(self):
        # 1.4933 s of voice + the renderer's 0.4 s gap + 0.3 s hold
        # rounds up to 66 frames at 30 fps. Output-level -shortest used
        # to stop at the shorter audio stream and discard the last frame.
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            Image.new("RGB", (320, 180), "green").save(p / "image.png")
            sf.write(p / "voice.wav", np.zeros(round(1.4933 * 44100), dtype=np.float32), 44100)
            scene = {"image": str(p / "image.png"), "audio": [str(p / "voice.wav")],
                     "captions": [], "hold": 0.3, "transition": "cut", "oversample": 1}
            out, dur = render_scene(1, scene, 320, 180, 30, p, 24, "ultrafast")
            decoded = subprocess.run(
                [FFMPEG, "-v", "error", "-i", str(out), "-map", "0:v:0", "-vf", "scale=8:8,format=gray",
                 "-fps_mode", "passthrough", "-f", "rawvideo", "-"],
                capture_output=True, check=True,
            ).stdout
            self.assertEqual(len(decoded) // 64, round(dur * 30))

    def test_render_visibly_zooms_in_then_out(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            image = Image.new("RGB", (320, 180), "black")
            ImageDraw.Draw(image).rectangle((64, 55, 76, 110), fill="white")
            image.save(p / "test.png")
            sf.write(p / "voice.wav", np.zeros(5 * 24000, dtype=np.float32), 24000)
            scene = {"shots": [{"image": str(p / "test.png")}], "audio": [str(p / "voice.wav")],
                     "captions": [], "hold": 0, "transition": "cut", "oversample": 1.0,
                     "fx": {"continuous": True, "mode": "oscillate", "zoom": 0.18, "drift": 0}}
            out, dur = render_scene(1, scene, 320, 180, 15, p, 20, "ultrafast")
            positions = []
            for t in (0.3, dur / 2, dur - 0.3):
                row = frame(out, t)[80, :140, :].mean(axis=1)
                positions.append(int(np.flatnonzero(row > 180)[0]))
            # Left marker moves outward while zooming in, then back inward.
            self.assertLess(positions[1] + 4, positions[0], positions)
            self.assertLess(positions[1] + 4, positions[2], positions)

    def test_multiple_shots_change_without_interrupting_audio(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            Image.new("RGB", (320, 180), "red").save(p / "red.png")
            # Different, odd source dimensions must still concat with square pixels.
            Image.new("RGB", (321, 181), "blue").save(p / "blue.png")
            samples = np.arange(4 * 24000, dtype=np.float32) / 24000
            sf.write(p / "voice.wav", 0.3 * np.sin(2 * np.pi * 220 * samples), 24000)
            scene = {"shots": [{"image": str(p / "red.png")}, {"image": str(p / "blue.png")}],
                     "audio": [str(p / "voice.wav")], "captions": [], "hold": 0,
                     "transition": "cut", "oversample": 1,
                     "fx": {"continuous": True, "mode": "oscillate", "drift": 0}}
            out, dur = render_scene(1, scene, 320, 180, 15, p, 20, "ultrafast")
            red = frame(out, 0.5)[80, 160]
            blue = frame(out, dur - 0.5)[80, 160]
            self.assertGreater(int(red[0]), int(red[2]) + 100)
            self.assertGreater(int(blue[2]), int(blue[0]) + 100)
            self.assertGreater(dur, 4)
            for t in (dur / 2 - 0.07, dur / 2 + 0.07):
                self.assertGreater(int(frame(out, t)[80, 160].max()), 100)
            decoded = subprocess.run([FFMPEG, "-v", "error", "-i", str(out), "-map", "0:a:0",
                                      "-f", "f32le", "-ac", "1", "-ar", "24000", "-"],
                                     capture_output=True, check=True).stdout
            audio = np.frombuffer(decoded, dtype=np.float32)
            center = int(dur / 2 * 24000)
            self.assertGreater(float(np.sqrt(np.mean(audio[center - 1200:center + 1200] ** 2))), 0.1)


if __name__ == "__main__":
    unittest.main()
