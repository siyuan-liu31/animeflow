"""Check local, single-track SRT timing and required dialogue against a CFR plan."""
import argparse
from pathlib import Path
import sys

SKILLS = Path(__file__).resolve().parents[1] / "skills"
sys.path.insert(0, str(SKILLS / "anime-recap" / "scripts"))
sys.path.insert(0, str(SKILLS / "jianying-anime-edit" / "scripts"))
from retime_subtitles import parse_srt
from timeline import read_plan


def load_cues(path):
    cues = parse_srt(path.read_text(encoding="utf-8-sig"), path)
    if not cues:
        raise ValueError(f"Empty track: {path.name}")
    return cues


def check(plan, subtitles, required, tolerance):
    fps, frames = read_plan(plan)
    end_ms = round(frames[-1] * 1000 / fps)
    cues = load_cues(subtitles)
    previous = 0
    for n, cue in enumerate(cues, 1):
        if cue.start < previous or cue.end > end_ms:
            raise ValueError(f"Cue {n} overlaps, is unordered or exceeds the final frame")
        previous = cue.end
    expected = load_cues(required) if required else []
    matched = set()
    for n, line in enumerate(expected, 1):
        for i, cue in enumerate(cues):
            if (i not in matched and abs(cue.start - line.start) <= tolerance
                    and abs(cue.end - line.end) <= tolerance
                    and "".join(cue.text.split()) == "".join(line.text.split())):
                matched.add(i)
                break
        else:
            raise ValueError(f"Missing or changed required cue {n} at {line.start} ms")
    print(f"frames={frames[-1]} duration_ms={end_ms} cues={len(cues)} required={len(matched)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("subtitles", type=Path)
    parser.add_argument("--required", type=Path, help="Expected dialogue in final timeline coordinates")
    parser.add_argument("--tolerance-ms", type=int, default=0)
    args = parser.parse_args()
    if args.tolerance_ms < 0:
        parser.error("tolerance must be nonnegative")
    try:
        check(args.plan, args.subtitles, args.required, args.tolerance_ms)
    except (KeyError, OSError, TypeError, ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
