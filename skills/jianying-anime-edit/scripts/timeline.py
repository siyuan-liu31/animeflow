"""Validate confirmed CFR boundaries and optionally compare a cutcli ZIP or a movie."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import zipfile

def require(ok, message):
    if not ok:
        raise ValueError(message)

def read_plan(file):
    plan = json.loads(file.read_text(encoding="utf-8-sig"))
    fps, cuts = Fraction(str(plan["fps"])), plan["cuts"]
    require(fps > 0, "FPS must be positive")
    require(isinstance(cuts, list) and len(cuts) >= 2 and cuts[0] == 0 and
            all(type(i) is int for i in cuts) and all(a < b for a,b in zip(cuts,cuts[1:])),
            "cuts must be strictly increasing integer frames from 0 through the exclusive end")
    return fps, cuts

def check_zip(path, track, fps, times):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        files = [p for p in names if Path(p).name == "draft_info.json" and "Timelines" not in Path(p).parts]
        require(len(files) == 1, "Expected a single cutcli draft_info.json")
        name = files[0]
        d = json.loads(z.read(name))
        require(Fraction(str(d["fps"])) == fps, "draft FPS mismatch")
        require(abs(d["duration"] - times[-1]) <= 1, "draft duration mismatch")
        choices = [i for i,t in enumerate(d["tracks"]) if t["type"] == "video" and
                   len(t["segments"]) == len(times)-1]
        if track is None:
            require(len(choices) == 1, "Specify --track with a zero-based draft track index")
            track = choices[0]
        require(track in choices, "video track or segment count mismatch")
        segments = d["tracks"][track]["segments"]
        for i, seg in enumerate(segments):
            r = seg["target_timerange"]
            a, b = r["start"], r["start"] + r["duration"]
            require(abs(a-times[i])<=1 and abs(b-times[i+1])<=1,
                    f"segment {i+1} expected {times[i:i+2]} us, found {[a,b]}")
        # Check only local media references, never extract files or follow external paths.
        resources = {Path(p).name for p in names if "Resources" in Path(p).parts and z.getinfo(p).file_size}
        files = [m["path"] for k in ("videos","audios") for m in d["materials"].get(k,[]) if m.get("path")]
        require(files, "No packaged media paths")
        missing = [s for s in files if Path(s.replace(chr(92),"/")).name not in resources]
        require(not missing, f"{len(missing)} media references missing from Resources")
        print(f"draft track={track} boundaries OK, {len(files)} resource names found")

def check_movie(path, fps, total):
    result = subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=avg_frame_rate,time_base:packet=pts","-of","json",str(path.resolve())])
    info = json.loads(result)
    stream = info["streams"][0]
    scale = Fraction(stream["time_base"]) * fps
    stamps = sorted(int(p["pts"]) for p in info["packets"])
    require(len(stamps)==total, f"{len(stamps)} video packets, expected {total}")
    require(abs(float(Fraction(stream["avg_frame_rate"])/fps)-1)<0.0001,"average frame rate mismatch")
    drift = max(abs((t-stamps[0])*scale-i) for i,t in enumerate(stamps))
    require(drift <= max(scale, Fraction(1,100)), f"PTS drift {float(drift):.3f} frames, check VFR")
    print(f"{path.name} CFR packet timing OK, first PTS {stamps[0]} ticks")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan", type=Path, help='JSON with fps and cuts including exclusive end')
    p.add_argument("--draft", type=Path, help="Packaged cutcli ZIP with one main segment per shot")
    p.add_argument("--track", type=int, help="Index in all tracks, starting at zero")
    p.add_argument("--movie", action="append", type=Path, default=[], help="CFR movie with one packet per frame")
    p.add_argument("--table", action="store_true", help="Print shot boundaries as TSV")
    args = p.parse_args()
    try:
        fps, cuts = read_plan(args.plan)
        times = [round(i * 1_000_000 / fps) for i in cuts]
        if args.table:
            print("shot\tstart_frame\tend_frame\tframes\tstart_us\tduration_us")
            for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
                print(i+1,a,b,b-a,times[i],times[i+1]-times[i],sep="\t")
        else:
            print(f"fps={fps} shots={len(cuts)-1} frames={cuts[-1]} duration_us={times[-1]}")
        if args.draft:
            check_zip(args.draft,args.track,fps,times)
        for movie in args.movie:
            check_movie(movie,fps,cuts[-1])
    except (ValueError, KeyError, IndexError, TypeError, ZeroDivisionError, OSError,
            zipfile.BadZipFile, subprocess.CalledProcessError) as e:
        p.error(str(e))
if __name__ == "__main__":
    main()
