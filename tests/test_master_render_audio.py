import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from make_video import FFMPEG, render_scene  # noqa: E402
from master_render_audio import extract_timed_audio  # noqa: E402


class MasterAudioTests(unittest.TestCase):
    def test_extraction_preserves_timing_across_aac_scene_joins(self):
        """Decoded overlaps must not accumulate into narration/picture drift."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scenes = []
            for index in range(8):
                image = root / f"image-{index}.png"
                Image.new("RGB", (128, 72), "red" if index % 2 == 0 else "blue").save(image)
                voice = root / f"voice-{index}.wav"
                times = np.arange(int(0.25 * 24000)) / 24000
                sf.write(voice, (0.5 * np.sin(2 * np.pi * 350 * times)).astype(np.float32), 24000)
                config = {"image": str(image), "audio": [str(voice)], "captions": [],
                          "hold": 0.2, "transition": "cut", "oversample": 1}
                scene, _ = render_scene(index + 1, config, 128, 72, 30, root, 28, "ultrafast")
                scenes.append(scene)

            manifest = root / "concat.txt"
            manifest.write_text("".join(f"file '{path}'\n" for path in scenes))
            render = root / "render.mp4"
            subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0",
                            "-i", str(manifest), "-c", "copy", str(render)], check=True)
            master = root / "master.wav"
            extract_timed_audio(render, master)

            # Sample the first frame and each red/blue scene change using the
            # actual presentation timestamps, rather than nominal durations.
            result = subprocess.run([
                FFMPEG, "-hide_banner", "-nostats", "-loglevel", "info", "-i", str(render),
                "-vf", "select='eq(n,0)+gt(scene,0.1)',showinfo", "-an", "-f", "null", "-",
            ], capture_output=True, text=True, check=True)
            starts = [float(value) for value in re.findall(r"pts_time:\s*([\d.]+)", result.stderr)]
            self.assertEqual(len(starts), len(scenes), starts)

            audio, rate = sf.read(master)
            offsets = []
            for start in starts:
                lo = max(0, round((start - 0.05) * rate))
                hi = min(len(audio), round((start + 0.30) * rate))
                crossings = np.flatnonzero(np.abs(audio[lo:hi]) > 0.05)
                self.assertGreater(len(crossings), 0, start)
                offsets.append((lo + int(crossings[0])) / rate - start)
            # All beeps begin at the same place in their scene. The AAC join
            # regression used to accumulate roughly 170 ms over these scenes.
            self.assertLess(max(offsets) - min(offsets), 0.025, offsets)


if __name__ == "__main__":
    unittest.main()
