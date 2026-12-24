"""Build one forward VCut curve from absolute edit frames and local source poses."""
import argparse
from bisect import bisect_left, bisect_right
import csv
from fractions import Fraction
import json
import math
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def curve(plan):
    fps = Fraction(str(plan["fps"]))
    count = plan["source_frames"]
    keys = plan["keys"]
    require(fps > 0 and type(count) is int and count > 0, "Invalid fps or source_frames")
    require(isinstance(keys, list) and len(keys) >= 2, "Need at least two keys")
    require(all(isinstance(pair, list) and len(pair) == 2 for pair in keys),
            "Each key needs [edit_frame, source_frame]")
    for x, y in keys:
        require(type(x) is int and x >= 0 and type(y) in (int, float)
                and 0 <= y <= count - 1, "Invalid edit frame or source position")
    start = keys[0][0]
    length = keys[-1][0] - start + 1
    require(length <= 1_000_000, "Single shot exceeds one million frames. Check frame units.")
    slopes = []
    for (x, y), (u, v) in zip(keys, keys[1:]):
        require(u > x and v >= y, "Use increasing edit frames and forward poses per shot")
        slopes.append((v - y) / (u - x))
    hits = plan["hits"]
    require(isinstance(hits, list) and hits, "Specify the intended contact(s)")
    pins = dict(keys)
    report = []
    for pair in hits:
        require(isinstance(pair, list) and len(pair) == 2, "Each hit needs [seconds, pose]")
        seconds, pose = pair
        stamp = Fraction(str(seconds))
        frame = math.floor(stamp * fps + Fraction(1, 2))
        require(stamp >= 0 and start <= frame < start + length, "Beat outside shot")
        require(type(pose) is int and pins.get(frame) == pose,
                f"Pin source pose {pose} at edit frame {frame} in keys")
        report.append(dict(frame=frame, local=frame-start, pose=pose,
                           grid_ms=round(float((frame/fps-stamp)*1000), 3)))

    # Harmonic means limit the transition across steep ramps. A hold has flat ends.
    tangents = [slopes[0]]
    for a, b in zip(slopes, slopes[1:]):
        tangents.append(2 * a * b / (a + b) if a and b else 0)
    tangents.append(slopes[-1])
    values = []
    for i, ((x, y), (u, v)) in enumerate(zip(keys, keys[1:])):
        for frame in range(x, u):
            t = (frame - x) / (u - x)
            offset = (u - x) * t * (1 - t) * ((1 - t) * tangents[i] - t * tangents[i+1])
            values.append(round(y + (v-y) * t*t * (3-2*t) + offset, 9))
    values.append(round(keys[-1][1], 9))
    for hit in report:
        # Exactly half way can round to either neighbor in the decoder.
        boundary = hit["pose"] - 0.5
        hit["first_nearest"] = start + bisect_left(values, boundary)
        hit["first_strict"] = start + bisect_right(values, boundary)
    return values, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        values, hits = curve(json.loads(args.plan.read_text(encoding="utf-8-sig")))
        with args.output.open("x", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["output_frame", "source_frame"])
            writer.writerows(enumerate(values))
        print(json.dumps(dict(frames=len(values), hits=hits)))
    except (OSError, KeyError, TypeError, ValueError, ZeroDivisionError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
