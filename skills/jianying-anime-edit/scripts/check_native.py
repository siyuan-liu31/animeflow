"""Check a lossless native trim before grading and its dimensions before decimation."""
import argparse
import json
import math
from pathlib import Path
import subprocess


def probe(path, count=False):
    fields = "width,height,pix_fmt,nb_read_frames"
    args = ["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "v:0"]
    if count:
        args.append("-count_frames")
    data = subprocess.check_output(args + ["-show_entries", "stream=" + fields,
                                           "-of", "json", str(path.resolve(strict=True))])
    streams = json.loads(data)["streams"]
    if not streams:
        raise ValueError(f"Missing video stream in {path.name}")
    return streams[0]


def digest(path, fmt, start=None, frames=None):
    args = ["ffmpeg", "-v", "error", "-xerror", "-nostdin", "-protocol_whitelist", "file",
            "-threads", "2"]
    if start is not None:
        args += ["-ss", str(start)]
    args += ["-i", str(path.resolve(strict=True)), "-map", "0:v:0", "-an", "-fps_mode",
             "passthrough", "-pix_fmt", fmt, "-c:v", "rawvideo", "-threads", "1"]
    if frames is not None:
        args += ["-frames:v", str(frames)]
    result = subprocess.check_output(args + ["-f", "hash", "-hash", "sha256", "-"], text=True)
    return result.strip()


def check(original, clean, start, frames, graded=None):
    if not math.isfinite(start) or start < 0 or frames < 1:
        raise ValueError("Expected nonnegative start and positive frame count")
    src = probe(original)
    size = (src["width"], src["height"])
    for stage, path in [("trim", clean), ("graded", graded)]:
        if path is None:
            continue
        stream = probe(path, count=True)
        actual = (stream["width"], stream["height"])
        if size != actual:
            raise ValueError(f"{stage} resolution {actual} differs from original {size}")
        if int(stream["nb_read_frames"]) != frames:
            raise ValueError(f"{stage} frame count differs from selected range")
        if stage == "trim" and stream["pix_fmt"] != src["pix_fmt"]:
            raise ValueError("Lossless trim must preserve source pixel format")
    expected = digest(original, src["pix_fmt"], start, frames)
    if digest(clean, src["pix_fmt"]) != expected:
        raise ValueError("Decoded frames differ from the selected original range")
    return {"width": size[0], "height": size[1], "frames": frames,
            "decoded": expected, "gradedSizeChecked": graded is not None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("clean", type=Path)
    parser.add_argument("--start", type=float, required=True, help="source seconds")
    parser.add_argument("--frames", type=int, required=True)
    parser.add_argument("--graded", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(check(args.original, args.clean, args.start, args.frames, args.graded)))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
