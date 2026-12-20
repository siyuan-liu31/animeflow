"""Convert confirmed edit boundaries in integer milliseconds into an AnimeFlow CFR plan."""
import argparse
from fractions import Fraction
import json
from pathlib import Path


def convert(data):
    fps = Fraction(str(data["fps"]))
    markers = data["cuts_ms"]
    if fps <= 0:
        raise ValueError("fps must be positive")
    if (not isinstance(markers, list) or len(markers) < 2 or markers[0] != 0
            or any(type(ms) is not int for ms in markers)):
        raise ValueError("cuts_ms needs integer milliseconds from zero through the exclusive end")
    frames = []
    for index, ms in enumerate(markers):
        frame = round(fps * ms / 1000)
        if frames and frame <= frames[-1]:
            raise ValueError(f"boundary {index + 1} at {ms} ms overlaps or precedes the previous frame")
        frames.append(frame)
    return {"fps": str(fps), "cuts": frames}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("markers", type=Path)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        plan = convert(json.loads(args.markers.read_text(encoding="utf-8-sig")))
        with args.plan.open("x", encoding="utf-8") as out:
            print(json.dumps(plan), file=out)
    except (KeyError, OSError, TypeError, ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
