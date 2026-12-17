#!/usr/bin/env python3
"""Recheck the committed Episode 15 Short after following its rebuild notes.

Requires the regular project requirements plus opencv-python-headless. Run
from the repository root. The checks are episode-specific and generate review
frames under .arena/ep15 and the measured JSON report under docs/.
"""

import hashlib
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import imageio_ffmpeg
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw
from scipy.signal import correlate

sys.path.insert(0, "tools")
from make_video import partition_frames
from caption_scenes import scene_cues

FF = imageio_ffmpeg.get_ffmpeg_exe()
v = Path("video/mahabharat-ep15/pandavas-secret-year-short.mp4")
raw = Path(".arena/ep15/short-raw.mp4")
cfg = json.loads(Path("playlist/mahabharat/ep15/short-cinematic/scenes.json").read_text())
ss = cfg["scenes"]
fps = 30


def run(args):
    p = subprocess.run([FF, *map(str, args)], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(p.stderr[-3000:])
    return p


banner = subprocess.run([FF, "-hide_banner", "-i", str(v)], capture_output=True, text=True).stderr
m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", banner)
assert m, banner
dur = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
assert 45 <= dur <= 55, dur
m = re.search(r"Video: .*?, (\d+)x(\d+) \[SAR (\d+:\d+).*?start (\d+\.\d+)", banner)
assert m, banner
assert (int(m[1]), int(m[2]), m[3]) == (1080, 1920, "1:1")
firstpts = float(m[4])
starts = []
startframes = []
clips = []
cuts = []
lens = []
n = 0
for i, s in enumerate(ss, 1):
    assert len(s["audio"]) == len(s["transcript"]) == len(s["speakers"]) == 1
    path = Path(s["audio"][0])
    info = sf.info(path)
    assert info.samplerate == 44100
    assert (
        s["transcript"][0]
        == Path(f"playlist/mahabharat/ep15/short/clip-{i:02}.txt").read_text().strip()
    )
    assert s["captions"] == scene_cues(s, 30)
    assert s["fx"]["continuous"] and s["fx"]["mode"] == "oscillate"
    for q in s["shots"]:
        with Image.open(q["image"]) as im:
            im.verify()
        assert "phase" in q["fx"]
    startframes.append(n)
    starts.append(n / fps)
    clips.append((path, info, n / fps))
    frames = round(
        (info.frames + int(0.4 * info.samplerate) + int(float(s["hold"]) * info.samplerate))
        / info.samplerate
        * fps
    )
    for f in partition_frames(frames, len(s["shots"])):
        if n:
            cuts.append(n)
        n += f
        lens.append(f / fps)
assert n == 1626 and len(lens) == 13
print("Predicted frames:", n, "container seconds:", dur, flush=True)
run(["-v", "error", "-xerror", "-i", v, "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"])
p = run(
    [
        "-hide_banner",
        "-loglevel",
        "info",
        "-i",
        v,
        "-map",
        "0:v:0",
        "-vf",
        "showinfo",
        "-fps_mode",
        "passthrough",
        "-f",
        "null",
        "-",
    ]
)
pts = [float(x) for x in re.findall(r"\bn:\s*\d+\s+pts:\s*-?\d+\s+pts_time:([\d.\-]+)", p.stderr)]
assert len(pts) == n and all(a < b for a, b in zip(pts, pts[1:])), len(pts)
cap = cv2.VideoCapture(str(v))
sample = [45, 160, 285, 405, 525, 645, 765, 885, 1005, 1125, 1245, 1365, 1515, 1590]
request = {z for k in cuts for z in (k - 1, k)} | set(sample)
mid = round(lens[0] * fps / 2)
end = round(lens[0] * fps) - 4
motion = [3, mid, end]
request.update(motion)
frames = {}
idx = 0
while cap.grab():
    if idx in request:
        ok, im = cap.retrieve()
        assert ok
        if idx in sample:
            frames[("sample", idx)] = im.copy()
        if idx in motion:
            frames[("motion", idx)] = im[180:1550, 70:1010].copy()
        if idx in cuts or idx + 1 in cuts:
            small = cv2.resize(im[180:1550, 70:1010], (180, 263))
            frames[("cut", idx)] = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    idx += 1
cap.release()
assert idx == n, idx
cutresults = []
for k in cuts:
    delta = float(np.mean(cv2.absdiff(frames[("cut", k - 1)], frames[("cut", k)])))
    cutresults.append(
        {
            "frame": k,
            "predicted_s": round(k / fps, 3),
            "decoded_pts_s": round(pts[k], 5),
            "mean_luma_difference": round(delta, 3),
        }
    )
assert min(x["mean_luma_difference"] for x in cutresults) > 3, [
    (x["predicted_s"], x["mean_luma_difference"]) for x in cutresults
]


def reg(a, b):
    a = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
    b = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    orb = cv2.ORB_create(nfeatures=5000)
    k1, d1 = orb.detectAndCompute(a, None)
    k2, d2 = orb.detectAndCompute(b, None)
    pairs = cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(d1, d2, k=2)
    good = [x for x, y in pairs if x.distance < 0.72 * y.distance]
    p1 = np.float32([k1[x.queryIdx].pt for x in good])
    p2 = np.float32([k2[x.trainIdx].pt for x in good])
    M, mask = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=3)
    assert M is not None and len(good) > 20
    return {
        "scale": round(float(math.hypot(M[0, 0], M[0, 1])), 5),
        "matches": len(good),
        "inliers": int(mask.sum()),
    }


zoom_in = reg(frames[("motion", motion[0])], frames[("motion", motion[1])])
zoom_out = reg(frames[("motion", motion[1])], frames[("motion", motion[2])])
assert zoom_in["scale"] > 1.04 and zoom_out["scale"] < 0.96
p = run(
    [
        "-hide_banner",
        "-i",
        v,
        "-map",
        "0:v:0",
        "-vf",
        "blackdetect=d=0.06:pix_th=0.10",
        "-an",
        "-f",
        "null",
        "-",
    ]
)
black = re.findall(r"black_start:([\d.]+) black_end:([\d.]+) black_duration:([\d.]+)", p.stderr)
assert not black, black
p = run(
    [
        "-hide_banner",
        "-nostats",
        "-i",
        v,
        "-map",
        "0:a:0",
        "-af",
        "ebur128=peak=true",
        "-f",
        "null",
        "-",
    ]
)
ms = list(re.finditer(r"Summary:\s*\n", p.stderr))
assert ms
summ = p.stderr[ms[-1].end() :]
l = re.search(r"I:\s*(-?\d+(?:\.\d+)?) LUFS", summ)
pk = re.search(r"Peak:\s*(-?\d+(?:\.\d+)?) dBFS", summ)
assert l and pk
lufs = float(l[1])
peak = float(pk[1])
assert -21 < lufs < -13 and peak < 0, (lufs, peak)
timing = []
with tempfile.TemporaryDirectory(prefix="ep15qa-") as td:
    wav = Path(td) / "decoded.wav"
    run(
        [
            "-y",
            "-v",
            "error",
            "-i",
            v,
            "-map",
            "0:a:0",
            "-ar",
            "44100",
            "-ac",
            "1",
            "-c:a",
            "pcm_f32le",
            wav,
        ]
    )
    mix, sr = sf.read(wav, dtype="float32")
    assert sr == 44100
    max_sample = float(np.max(np.abs(mix)))
    clipped = int(np.count_nonzero(np.abs(mix) >= 1.0))
    assert clipped == 0
    for (path, info, start), fstart in zip(clips, startframes):
        source, s = sf.read(path, dtype="float32")
        assert s == sr
        win = round(0.7 * sr)
        span = round(0.25 * sr)
        for frac in (0.2, 0.5, 0.8):
            center = round(len(source) * frac)
            best = None
            for pos in range(
                max(0, center - round(0.5 * sr)),
                min(len(source) - win, center + round(0.5 * sr)),
                round(0.08 * sr),
            ):
                x = source[pos : pos + win]
                rms = float(np.sqrt(np.mean(x * x)))
                if best is None or rms > best[0]:
                    best = (rms, pos)
            assert best and best[0] > 0.008, (path, best)
            pos = best[1]
            x = source[pos : pos + win]
            x = x - x.mean()
            approx = round((start + pos / sr) * sr)
            lo = max(0, approx - span)
            hi = min(len(mix), approx + win + span)
            y = mix[lo:hi]
            cross = correlate(y, x, mode="valid", method="fft")
            cs = np.r_[0, np.cumsum(y, dtype=np.float64)]
            cs2 = np.r_[0, np.cumsum(y.astype(np.float64) ** 2)]
            a = cs[win:] - cs[:-win]
            b = cs2[win:] - cs2[:-win]
            den = np.sqrt(np.maximum((b - a * a / win) * np.sum(x.astype(np.float64) ** 2), 1e-20))
            scores = cross / den
            j = int(np.argmax(scores))
            corr = float(scores[j])
            offset = (lo + j - approx) / sr
            relative = (offset - (pts[fstart] - start)) * 1000
            assert corr > 0.55 and abs(relative) < 80, (path, corr, relative)
            timing.append(
                {
                    "clip": path.name,
                    "position_s": round(pos / sr, 2),
                    "correlation": round(corr, 3),
                    "narration_minus_picture_ms": round(relative, 2),
                }
            )
master, msr = sf.read("audio/mahabharat-ep15-short/master.flac", dtype="int16")
pcm, psr = sf.read(".arena/ep15/short-master.wav", dtype="int16")
assert msr == psr and np.array_equal(master, pcm)


def md5(path):
    p = run(["-v", "error", "-i", path, "-map", "0:v:0", "-c", "copy", "-f", "md5", "-"])
    m = re.search(r"MD5=([a-f0-9]+)", p.stdout)
    assert m
    return m[1]


a, b = md5(raw), md5(v)
assert a == b
thumbs = []
for i in sample:
    im = Image.fromarray(cv2.cvtColor(frames[("sample", i)], cv2.COLOR_BGR2RGB))
    im.thumbnail((270, 480))
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, 65, 25), fill="black")
    draw.text((4, 4), f"{i/fps:.1f}s", fill="white")
    thumbs.append(im)
for start in range(0, len(thumbs), 8):
    group = thumbs[start : start + 8]
    sheet = Image.new("RGB", (270 * 4, 480 * math.ceil(len(group) / 4)))
    for i, im in enumerate(group):
        sheet.paste(im, ((i % 4) * 270, (i // 4) * 480))
    sheet.save(f".arena/ep15/short-review-{1+start//8}.jpg", quality=90)
for idx in [405, 645, 765, 1125, 1245, 1515]:
    Image.fromarray(cv2.cvtColor(frames[("sample", idx)], cv2.COLOR_BGR2RGB)).save(
        f".arena/ep15/short-frame-{idx}.jpg", quality=94
    )
result = {
    "media": {
        "duration": dur,
        "width": 1080,
        "height": 1920,
        "sar": "1:1",
        "video_start_pts": firstpts,
        "bytes": v.stat().st_size,
        "sha256": hashlib.sha256(v.read_bytes()).hexdigest(),
    },
    "predicted_duration": round(n / fps, 3),
    "decoded_frames": len(pts),
    "expected_frames": n,
    "scene_starts_predicted": [round(x, 3) for x in starts],
    "shots": len(lens),
    "clips": len(ss),
    "cues": sum(len(s["captions"]) for s in ss),
    "shot_duration_range_s": [round(min(lens), 3), round(max(lens), 3)],
    "decode_loudness": {
        "strict_complete_decode": True,
        "black_intervals": black,
        "integrated_lufs": lufs,
        "true_peak_dbtp": peak,
    },
    "cuts": cutresults,
    "cut_method": "All expected cut frame PTS and cropped-frame luma changes measured on decoded video.",
    "motion": {"in": zoom_in, "out": zoom_out},
    "audio": {
        "peak_sample": round(max_sample, 5),
        "samples_at_full_scale": clipped,
        "timing": timing,
    },
    "raw_video_md5": a,
    "final_video_md5": b,
    "master_matches_pcm": True,
    "captions": "Proportional estimates, not word-level forced alignment.",
    "subjective_audio_listening": "not performed",
}
Path("docs/mahabharat-ep15-short-qa.json").write_text(
    json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
)
print(
    "QA passed. cuts",
    len(cuts),
    "min luma diff",
    min(x["mean_luma_difference"] for x in cutresults),
    "motion",
    zoom_in,
    zoom_out,
    "loudness",
    lufs,
    peak,
    "sync ms",
    min(x["narration_minus_picture_ms"] for x in timing),
    max(x["narration_minus_picture_ms"] for x in timing),
    "corr",
    min(x["correlation"] for x in timing),
    max(x["correlation"] for x in timing),
    flush=True,
)
