#!/usr/bin/env python3
"""Mix a rendered episode without shifting the narration against its scenes.

The input must be a dry render (no music in the scenes configuration). Extract
its already-edited audio on the actual presentation timeline, reconciling small
AAC timestamp overlaps or gaps at concatenated scene boundaries. This preserves
the renderer's pauses and per-scene fades before the low-noise music mix.

    python tools/master_render_audio.py raw.mp4 audio/master.wav audio/music/cavern-bed.wav video/out.mp4 --music 0.10
"""
import argparse
import shutil
import subprocess
from pathlib import Path

from fix_video_audio import FF, rebuild


def extract_timed_audio(render: Path, master: Path) -> None:
    """Decode narration while honoring timestamps across AAC scene joins.

    The concat demuxer can yield overlapping decoded AAC frames at scene
    boundaries. Writing those frames straight to PCM concatenates the overlaps
    and gradually delays speech relative to picture. Reconcile discrepancies
    of at least one millisecond with the actual media timeline instead.
    """
    subprocess.run([
        FF, "-y", "-v", "error", "-i", str(render), "-map", "0:a:0", "-vn",
        "-ac", "1", "-af", "aresample=44100:async=1:first_pts=0:min_hard_comp=0.001",
        "-c:a", "pcm_s16le", str(master),
    ], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("render", type=Path, help="Rendered video with dry scene narration")
    ap.add_argument("master", type=Path, help="Destination for the timed narration WAV")
    ap.add_argument("bed", type=Path, help="Background music WAV")
    ap.add_argument("output", type=Path, help="Final mixed MP4, distinct from render")
    ap.add_argument("--music", type=float, default=0.10)
    ap.add_argument("--loudness", default="-15.5")
    args = ap.parse_args()
    paths = [args.render, args.master, args.bed, args.output]
    if len({path.resolve() for path in paths}) != len(paths):
        ap.error("render, master, music bed and output must be different files")
    if not 0 <= args.music <= 1:
        ap.error("--music must be between 0 and 1")
    for path in (args.render, args.bed):
        if not path.is_file():
            ap.error(f"missing input: {path}")
    args.master.parent.mkdir(parents=True, exist_ok=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    extract_timed_audio(args.render, args.master)
    shutil.copyfile(args.render, args.output)
    dur = rebuild(args.output, args.master, args.bed, args.music, args.loudness)
    print(f"Mixed {args.output} ({dur:.2f}s); scene-timed narration: {args.master}")


if __name__ == "__main__":
    main()
