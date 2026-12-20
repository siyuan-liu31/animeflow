"""Map one reference shot onto a clean target shot. No media is modified."""

import argparse
import bisect
import itertools
import json
import math
import subprocess
import tempfile
from pathlib import Path


def analyze(exe, path, rotate="none"):
    with tempfile.TemporaryDirectory() as folder:
        report = Path(folder) / "motion.json"
        subprocess.run(
            [
                exe,
                "motion",
                "analyze",
                str(path.resolve()),
                "--rotate",
                rotate,
                "--output",
                str(report),
                "--run",
            ],
            check=True,
            stdout=subprocess.PIPE,
        )
        return json.loads(report.read_text(encoding="utf-8"))


def lerp(seq, t):
    u = min(len(seq) - 1, max(0.0, t))
    j = int(u)
    return seq[j] + (u - j) * (seq[min(len(seq) - 1, j + 1)] - seq[j])


def clock(shot):
    if shot.get("unstable"):
        raise ValueError("Dense cuts or flashes cannot drive automatic motion")
    n = shot["end"] - shot["start"]
    for key in ("speed", "progress", "camera"):
        if len(shot[key]) != n or n < 2:
            raise ValueError("Selected shot needs at least two frames and aligned samples")
    if not all(math.isfinite(x) and 0 <= x <= 1 for x in shot["progress"]):
        raise ValueError("Invalid motion progress")
    if not all(math.isfinite(x) and x >= 0 for x in shot["speed"]):
        raise ValueError("Invalid motion speed")
    if type(shot.get("peak")) is not int or not 0 <= shot["peak"] < n:
        raise ValueError("Invalid shot-relative motion peak")
    for delta in shot["camera"]:
        if len(delta) != 4 or not all(math.isfinite(d) for d in delta):
            raise ValueError("Invalid camera track")
    for event in shot.get("reversals", []):
        turn, end, origin = event["turn"], event["end"], event["returnTo"]
        if not all(type(i) is int for i in (turn, end, origin)) or not 0 <= origin < turn < end < n:
            raise ValueError("Invalid shot-relative replay interval")
    return n


def target_distance(speed):
    # Keep a floor so a held drawing doesn't force an abrupt jump in source time.
    distance = [0.0]
    for s in speed[1:]:
        distance.append(distance[-1] + 0.45 + 0.55 * min(3.0, s))
    return [v / distance[-1] for v in distance]


def inverse(distance, value):
    j = min(len(distance) - 1, max(1, bisect.bisect_left(distance, value)))
    return j - 1 + (value - distance[j - 1]) / (distance[j] - distance[j - 1])


def trajectory(shot):
    # Integrate the measured frame-to-frame similarity deltas in image space.
    tracks = [[0.0] for _ in range(4)]
    for delta in shot["camera"][1:]:
        for track, step, limit in zip(tracks, delta, (0.08, 0.08, 0.08, 6.0)):
            track.append(track[-1] + min(limit, max(-limit, step)))
    return tracks


def transfer(ref, target, n, fps, camera, track):
    count, source = clock(ref), clock(target)
    if not 2 <= n <= 250000 or not 0 < fps <= 240:
        raise ValueError("Invalid output clock")
    progress = ref["progress"]
    if any(a > b for a, b in itertools.pairwise(progress)) and not ref.get("reversals"):
        raise ValueError("Nonmonotone reference has no replay event")
    distances = target_distance(target["speed"])
    frames = [i * (count - 1) / (n - 1) for i in range(n)]
    positions = [min(source - 1, max(0.0, inverse(distances, lerp(progress, t)))) for t in frames]
    plan = {"frames": n, "time": [[i, round(pos, 6)] for i, pos in enumerate(positions)]}
    if camera == "off":
        return plan
    lag = min(n // 10, round(0.05 * fps))
    event = ref["reversals"][0]["turn"] if ref.get("reversals") else ref["peak"]
    impact = min(n - lag - 1, max(0, round(event * (n - 1) / (count - 1))))
    if camera == "impact" and impact == 0:
        impact = max(1, round((n - 1) * 0.18))
    plan.update(track=track, lag=lag, impact=impact, shutter=160)
    if camera == "impact":
        k = max(1, impact)
        plan.update(zoom=[[0, 1, 0.16, 0.55, 0.33, 1], [k, 1.22]], shake=0.014, overshoot=0.04)
        return plan

    # Subtract motion already present in the target, sampled on the new clock.
    # Lag uses a slightly shorter trajectory so the last key still lands in-shot.
    tracks = [[], [], [], []]
    for out, r, t in zip(tracks, trajectory(ref), trajectory(target)):
        values = [lerp(r, u) - lerp(t, p) for u, p in zip(frames, positions)]
        baseline = values[0]
        for i in range(n - lag):
            j = i * (n - 1) / max(1, n - lag - 1)
            out.append(
                sum(lerp(values, j + d) * w for d, w in ((-1, 0.2), (0, 0.6), (1, 0.2))) - baseline
            )
    x, y, z, rotation = tracks

    def limit(x, b):
        return max(-b, min(x, b))

    scale = min(0.22, max(0.0, -min(z)))
    for k, (dx, dy, dz, dr) in enumerate(zip(x, y, z, rotation)):
        cx, cy = limit(-dx, 0.12), limit(-dy, 0.12)
        zoom = max(1 + scale + limit(dz, 0.24), 1 / (1 - 2 * max(abs(cx), abs(cy))))
        for name, value in zip(("x", "y", "zoom", "rotation"), (cx, cy, zoom, limit(-dr, 15.0))):
            plan.setdefault(name, []).append([k, round(value, 6)])
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--reference", type=Path)
    group.add_argument("--report", type=Path)
    parser.add_argument("--rotate", choices=["none", "cw", "ccw"], default="none")
    parser.add_argument("--shot", type=int, default=1, help="One-based reference shot")
    parser.add_argument("--camera", choices=["reference", "off", "impact"], default="reference")
    parser.add_argument("--track", choices=["none", "auto", "eye", "face", "subject"], default="auto")
    parser.add_argument("--frames", type=int)
    parser.add_argument("--fps", type=float, default=60)
    parser.add_argument("--vcut", default="vcut")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.output.suffix.lower() != ".json" or args.output.exists():
            raise ValueError("Choose a new JSON file")
        if args.report and args.rotate != "none":
            raise ValueError("Rotate the reference at analysis time")
        report = (
            json.loads(args.report.read_text(encoding="utf-8"))
            if args.report
            else analyze(args.vcut, args.reference, args.rotate)
        )
        if report["version"] != 1 or not 1 <= args.shot <= len(report["shots"]):
            raise ValueError("Check report version and reference shot number")
        ref = report["shots"][args.shot - 1]
        target = analyze(args.vcut, args.target)
        if len(target["shots"]) != 1:
            raise ValueError("Trim the target to one shot before mapping")
        n = args.frames if args.frames is not None else round(clock(ref) * args.fps / report["fps"])
        plan = transfer(ref, target["shots"][0], n, args.fps, args.camera, args.track)
        data = json.dumps(plan, allow_nan=False, separators=(",", ":"))
        if len(data.encode("utf-8")) > 16 << 20:
            raise ValueError("Motion plan exceeds VCut’s 16 MiB limit. Split the shot first.")
        with args.output.open("x", encoding="utf-8") as f:
            f.write(data)
        print(
            json.dumps(
                {
                    "shot": args.shot,
                    "frames": n,
                    "fps": args.fps,
                    "reversals": ref["reversals"],
                    "camera": args.camera,
                    "output": str(args.output),
                },
                ensure_ascii=False,
            )
        )
    except (
        OSError,
        ValueError,
        KeyError,
        IndexError,
        TypeError,
        ArithmeticError,
        subprocess.CalledProcessError,
    ) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
