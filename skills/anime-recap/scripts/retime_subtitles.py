#!/usr/bin/env python3
"""Map text subtitles from source intervals to a project timeline at a constant speed per shot."""

import argparse
from dataclasses import dataclass
from fractions import Fraction
import json
from pathlib import Path
import re
import subprocess
import sys


TIMECODE = r"\d{2,}:[0-5]\d:[0-5]\d,\d{3}"
CUE_TIME = re.compile(rf"^({TIMECODE})\s*-->\s*({TIMECODE})(?:\s+.*)?$")


@dataclass(frozen=True)
class Cue:
    start: int
    end: int
    text: str


def milliseconds(timecode):
    hours, minutes, seconds, millis = map(int, re.split("[:,]", timecode))
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + millis


def timecode(value):
    seconds, millis = divmod(value, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{millis:03}"


def parse_srt(content, source):
    cues = []
    for block in re.split(r"\n[ \t]*\n", content.replace("\r\n", "\n").strip()):
        if not block:
            continue
        lines = block.splitlines()
        match = CUE_TIME.fullmatch(lines[1].strip()) if len(lines) >= 3 else None
        if not match or not lines[0].strip().isdigit():
            raise ValueError(f"{source.name} 的第 {len(cues) + 1} 条字幕不是有效的 SRT")
        start, end = map(milliseconds, match.groups())
        if end <= start:
            raise ValueError(f"{source.name} 的第 {len(cues) + 1} 条字幕结束时间须晚于开始")
        cues.append(Cue(start, end, "\n".join(lines[2:])))
    return cues


def read_cues(source, stream_index):
    if source.suffix.lower() == ".srt":
        if stream_index is not None:
            raise ValueError(f"外挂 SRT 不需要 stream_index：{source.name}")
        return parse_srt(source.read_text(encoding="utf-8-sig"), source)
    if stream_index is None:
        raise ValueError(f"请先用 ffprobe 核对文本字幕流，再填写 stream_index：{source.name}")
    result = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-protocol_whitelist", "file,pipe", "-i", str(source),
         "-map", f"0:{stream_index}", "-c:s", "srt", "-f", "srt", "-"],
        capture_output=True,
        timeout=120,
        check=False,
    )
    if result.returncode:
        raise ValueError(
            f"{source.name} 的字幕流 {stream_index} 提取失败。"
            f"请核对 stream_index 和字幕格式。\n{result.stderr.decode(errors='replace').strip()}"
        )
    return parse_srt(result.stdout.decode("utf-8-sig"), source)


def nonnegative_integer(value, label):
    if type(value) is not int or value < 0:
        raise ValueError(f"{label} 必须是非负整数")
    return value


def remap(manifest, minimum_overlap):
    shots = json.loads(manifest.read_text(encoding="utf-8-sig"))
    if not isinstance(shots, list) or not shots:
        raise ValueError("映射文件应为非空的原声片段数组")

    cached_cues = {}
    mapped = []
    empty_shots = []
    for number, shot in enumerate(shots, 1):
        label = f"第 {number} 个原声片段"
        if not isinstance(shot, dict) or not isinstance(shot.get("source"), str) or not shot["source"].strip():
            raise ValueError(f"{label} 缺少 source")
        source = (manifest.parent / shot["source"]).resolve(strict=True)
        source_start = nonnegative_integer(shot.get("source_start_ms"), f"{label} source_start_ms")
        source_end = nonnegative_integer(shot.get("source_end_ms"), f"{label} source_end_ms")
        timeline_start = nonnegative_integer(shot.get("timeline_start_ms"), f"{label} timeline_start_ms")
        if source_start >= source_end:
            raise ValueError(f"{label} 的源片出点须晚于入点")

        source_length = source_end - source_start
        timeline_end = nonnegative_integer(
            shot.get("timeline_end_ms", timeline_start + source_length),
            f"{label} timeline_end_ms",
        )
        if timeline_end <= timeline_start:
            raise ValueError(f"{label} 的成片出点须晚于入点")
        scale = Fraction(timeline_end - timeline_start, source_length)
        index = shot.get("stream_index")
        if index is not None:
            nonnegative_integer(index, f"{label} stream_index")
        key = (source, index)
        if key not in cached_cues:
            cached_cues[key] = read_cues(source, index)

        previous_count = len(mapped)
        for cue in cached_cues[key]:
            start = max(cue.start, source_start)
            end = min(cue.end, source_end)
            if end - start >= minimum_overlap:
                left = timeline_start + round((start - source_start) * scale)
                right = timeline_start + round((end - source_start) * scale)
                if left == right:
                    raise ValueError(f"{label} 变速后的字幕不足一毫秒，请核对切点")
                mapped.append(Cue(left, right, cue.text))
        if previous_count == len(mapped):
            empty_shots.append(number)

    return sorted(mapped, key=lambda cue: (cue.start, cue.end)), empty_shots


def main():
    parser = argparse.ArgumentParser(description="按源片区间和项目落点生成可导入剪映的 SRT")
    parser.add_argument("manifest", type=Path, help="原声片段映射 JSON")
    parser.add_argument("output", type=Path, help="新的输出 SRT 文件")
    parser.add_argument("--min-overlap-ms", type=int, default=1, help="保留的最短字幕交集，默认 1 毫秒")
    parser.add_argument("--require-cues", action="store_true", help="任一原声段缺少台词时停止写入")
    args = parser.parse_args()
    if args.min_overlap_ms < 1:
        parser.error("--min-overlap-ms 必须是正整数")

    try:
        cues, empty_shots = remap(args.manifest.resolve(), args.min_overlap_ms)
        if args.require_cues and empty_shots:
            raise ValueError(f"以下原声段没有可用字幕：{empty_shots}")
        if cues:
            content = "\n\n".join(
                f"{number}\n{timecode(cue.start)} --> {timecode(cue.end)}\n{cue.text}"
                for number, cue in enumerate(cues, 1)
            )
            with args.output.open("x", encoding="utf-8-sig", newline="\n") as output:
                output.write(content + "\n")
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print(str(exc), file=sys.stderr)
        return 1

    print(json.dumps({
        "cues": len(cues),
        "clips_without_cues": empty_shots,
        "output": str(args.output.resolve()) if cues else None,
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
