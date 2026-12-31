"""Map an approved shot list to packed native frames and a forward VCut curve."""
import argparse
import csv
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import tempfile


def plan(data):
    if Fraction(str(data["fps"])) <= 0:
        raise ValueError("fps must be positive")
    shots = data["shots"]
    if not isinstance(shots, list) or not shots:
        raise ValueError("shots must be a nonempty list")
    begin = base = 0
    result = []
    for number, shot in enumerate(shots, 1):
        src = shot["source"]
        lo, hi, end = shot["in"], shot["out"], shot["end"]
        drop = shot.get("drop", [])
        pins = shot.get("anchors", [])
        if not isinstance(src, str) or not src.strip():
            raise ValueError(f"shot {number} needs a source")
        if (not all(type(i) is int for i in (lo, hi, end))
                or not 0 <= lo < hi or end <= begin):
            raise ValueError(f"shot {number} has an invalid source or output range")
        if (not isinstance(drop, list) or any(type(i) is not int or not lo <= i < hi for i in drop)
                or len(set(drop)) != len(drop)):
            raise ValueError(f"shot {number} has duplicate or out-of-range exclusions")
        omit = set(drop)
        keep = [i for i in range(lo, hi) if i not in omit]
        if not keep or (end - begin == 1 and len(keep) > 1):
            raise ValueError(f"shot {number} needs a resolved frame selection")
        index = {v: base + j for j, v in enumerate(keep)}
        points = [(begin, base)]
        if not isinstance(pins, list):
            raise ValueError("anchors must be a list")
        for pair in pins:
            if (not isinstance(pair, list) or len(pair) != 2
                    or any(type(i) is not int for i in pair)):
                raise ValueError("expected [absolute output frame, original frame]")
            t, raw = pair
            if (not points[-1][0] < t < end - 1 or raw not in index
                    or index[raw] < points[-1][1]):
                raise ValueError(f"shot {number} has a missing, reversed or misplaced anchor")
            points.append((t, index[raw]))
        if end - begin > 1:
            points.append((end - 1, index[keep[-1]]))
        result.append((number, src, keep, points))
        base += len(keep)
        begin = end
    return result


def samples(points):
    for (a, x), (b, y) in zip(points, points[1:]):
        for t in range(a, b):
            yield t, x + (y - x) * (t - a) / (b - a)
    yield points[-1]


def inspect_video(path):
    fields = ("stream=width,height,pix_fmt,color_space,color_range,color_transfer,color_primaries,"
              "r_frame_rate,avg_frame_rate,sample_aspect_ratio:stream_side_data=rotation")
    info = subprocess.check_output([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "v:0",
        "-show_entries", fields, "-of", "json", str(path.resolve(strict=True))])
    streams = json.loads(info)["streams"]
    if not streams:
        raise ValueError("missing video")
    s = streams[0]
    if (s["pix_fmt"] != "yuv420p" or s.get("color_space") != "bt709"
            or s.get("color_range") != "tv" or s.get("color_transfer") not in (None, "unknown", "bt709")
            or s.get("color_primaries") not in (None, "unknown", "bt709")
            or s.get("sample_aspect_ratio", "1:1") not in ("1:1", "N/A")
            or any(item.get("rotation") for item in s.get("side_data_list", []))
            or Fraction(s["r_frame_rate"]) != Fraction(s["avg_frame_rate"])):
        raise ValueError("automatic packing needs square-pixel CFR SDR yuv420p, limited BT.709, no rotation")
    return s


def decoder(path):
    return ["ffmpeg", "-v", "error", "-nostdin", "-xerror", "-protocol_whitelist", "file",
            "-threads", "3", "-i", str(path.resolve(strict=True)), "-map", "0:v:0", "-an"]


def hashes(path):
    output = subprocess.check_output(decoder(path) + [
        "-fps_mode", "passthrough", "-c:v", "rawvideo", "-threads", "1",
        "-f", "framehash", "-hash", "sha256", "-"], text=True)
    return [line.rsplit(",", 1)[-1].strip() for line in output.splitlines()
            if line and not line.startswith("#")]


def pack(data, folder, graded):
    """The input contains exactly the unretimed, graded trims in shot-list order."""
    spec = inspect_video(graded)
    omit = set()
    total = 0
    for shot in data["shots"]:
        omit.update(total + n - shot["in"] for n in shot.get("drop", []))
        total += shot["out"] - shot["in"]
    original = hashes(graded)
    if len(original) != total:
        raise ValueError(f"expected {total} unretimed graded frames, found {len(original)}")
    expected = [v for n, v in enumerate(original) if n not in omit]
    reject = "+".join(f"eq(n,{n})" for n in sorted(omit)) or "0"
    rate = Fraction(spec["r_frame_rate"])
    vf = f"select='not({reject})',settb={rate.denominator}/{rate.numerator},setpts=N"
    with tempfile.TemporaryDirectory(dir=folder) as work:
        tmp = Path(work) / "packed.mp4"
        subprocess.run(decoder(graded) + [
            "-vf", vf, "-fps_mode", "passthrough", "-c:v", "libx264", "-threads", "3",
            "-qp", "0", "-preset", "ultrafast", "-colorspace", "bt709", "-color_range", "tv",
            str(tmp)], check=True)
        actual = inspect_video(tmp)
        if (any(actual.get(k) != spec.get(k) for k in ("width", "height", "r_frame_rate"))
                or hashes(tmp) != expected):
            raise ValueError("packed frame size, rate, sequence or decoded pixels changed")
        tmp.rename(folder / "packed.mp4")


def write_tables(shots, folder):
    with ((folder / "keep.csv").open("x", newline="", encoding="utf-8") as k,
          (folder / "curve.csv").open("x", newline="", encoding="utf-8") as c,
          (folder / "trace.csv").open("x", newline="", encoding="utf-8") as t):
        kept, curve, trace = [csv.writer(f) for f in (k, c, t)]
        kept.writerow(["packed", "shot", "source", "original"])
        curve.writerow(["output_frame", "source_frame"])
        trace.writerow(["output_frame", "shot", "source", "original_left", "original_right", "mix"])
        for num, src, keep, points in shots:
            base = points[0][1]
            for j, raw in enumerate(keep):
                kept.writerow([base + j, num, src, raw])
            for frame, position in samples(points):
                left = int(position)
                right = left + int(position > left)
                curve.writerow([frame, f"{position:.10f}"])
                trace.writerow([frame, num, src, keep[left - base], keep[right - base],
                                f"{position - left:.10f}"])


def export(data, folder, graded=None):
    shots = plan(data)
    if folder.exists() or folder.is_symlink():
        raise FileExistsError(f"Choose a new output folder: {folder}")
    # Keep incomplete maps private until the optional video has passed verification.
    with tempfile.TemporaryDirectory(dir=folder.parent) as scratch:
        staging = Path(scratch) / "mapped"
        staging.mkdir()
        write_tables(shots, staging)
        if graded is not None:
            pack(data, staging, graded)
        if folder.exists() or folder.is_symlink():
            raise FileExistsError(f"Output folder already exists: {folder}")
        staging.rename(folder)

    print(json.dumps({"fps": data["fps"], "shots": len(shots), "frames": data["shots"][-1]["end"],
                      "packed_verified": graded is not None,
                      "kept": sum(len(s[2]) for s in shots),
                      "excluded": sum(len(s.get("drop", [])) for s in data["shots"])}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--graded", type=Path, help="optionally pack and verify unretimed graded trims")
    args = parser.parse_args()
    try:
        export(json.loads(args.manifest.read_text(encoding="utf-8-sig")), args.folder, args.graded)
    except (OSError, TypeError, ValueError, KeyError, ZeroDivisionError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
