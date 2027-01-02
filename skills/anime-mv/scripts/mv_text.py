"""Render a silent title or single-line lyric strip as a transparent QuickTime file."""
import argparse
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile

TITLE = (1720, 640)
LYRICS = (1800, 256)
STAMP = r"(\d{2}):([0-5]\d):([0-5]\d),(\d{3})"


def millis(groups):
    h, m, s, ms = map(int, groups)
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def read_cues(path, fps, total, pins):
    """A cue covers all frame starts in [start,end). Pins use absolute milliseconds."""
    blocks = re.split(r"\n[ \t]*\n+", path.read_text(encoding="utf-8-sig").strip())
    cues = []
    previous = 0
    for i, block in enumerate(blocks, 1):
        lines = block.splitlines()
        if len(lines) != 3 or lines[0].strip() != str(i):
            raise ValueError(f"Expected one text line and sequential cue number at cue {i}")
        match = re.fullmatch(STAMP + r"\s*-->\s*" + STAMP, lines[1].strip())
        text = lines[2].strip()
        if not match or not text or re.search(r"<[^>]*>|\{\\", text):
            raise ValueError(f"Invalid timing or styled text at cue {i}")
        a, b = millis(match.groups()[:4]), millis(match.groups()[4:])
        first, stop = math.ceil(a * fps / 1000), math.ceil(b * fps / 1000)
        if a < previous or first >= min(stop, total) or b > round(1000 * total / fps):
            raise ValueError(f"Overlapping, empty or out-of-range cue {i}")
        pivot = pins.get(str(i))
        if str(i) in pins and (type(pivot) is not int or not a < pivot < b or " " not in text):
            raise ValueError(f"Cue {i} needs an interior millisecond and a word space")
        cues.append((first, min(stop, total), text, a, b, pivot))
        previous = b
    if set(pins) - {str(i) for i in range(1, len(cues) + 1)}:
        raise ValueError("Unknown cue in pins")
    return cues


def ease(value):
    u = max(0., min(1., value))
    return u * u * (3 - 2 * u)


def lettering(mask, text, font, size, y, width, stroke=0):
    from PIL import ImageDraw, ImageFont
    if not text.strip() or len(text.splitlines()) != 1:
        raise ValueError("Expected nonempty single-line text")
    draw = ImageDraw.Draw(mask)
    for px in range(size, int(size * .72), -2):
        face = ImageFont.truetype(str(font), px)
        bbox = draw.textbbox((0, 0), text, font=face, stroke_width=stroke)
        span = bbox[2] - bbox[0]
        height = bbox[3] - bbox[1]
        if span <= width and height <= size * 1.12:
            left = (mask.width - span) // 2
            draw.text((left - bbox[0], y - height // 2 - bbox[1]), text, 255,
                      font=face, stroke_width=stroke)
            return left, left + span, left - bbox[0] + face.getlength(text.partition(" ")[0])
    raise ValueError("Text too wide or tall. Rephrase the layout or split a lyric at a sung pause")


def star(draw, x, y, r):
    points = [(0, -1), (.18, -.19), (.78, 0), (.18, .19),
              (0, 1), (-.18, .19), (-.78, 0), (-.18, -.19)]
    draw.polygon([(x + i * r, y + j * r) for i, j in points], fill=255)


def painted(mask, top, bottom):
    from PIL import Image, ImageFilter, ImageChops
    edge = mask.filter(ImageFilter.MaxFilter(7))
    dark = ImageChops.add(edge.filter(ImageFilter.GaussianBlur(2)),
                          edge.filter(ImageFilter.GaussianBlur(11))).point(lambda x: x * .86)
    shadow = Image.new("RGBA", mask.size, (7, 16, 35))
    shadow.putalpha(dark)
    ink = Image.new("RGB", (1, 2))
    ink.putdata([top, bottom])
    ink = ink.resize(mask.size, Image.Resampling.BILINEAR)
    ink.putalpha(mask)
    return Image.alpha_composite(shadow, ink)


def title_layer(args):
    from PIL import Image, ImageDraw
    mask = Image.new("L", TITLE)
    center = 209 if args.credit or args.style == "snow" else TITLE[1] // 2
    lettering(mask, args.title, args.title_font or args.font, 219, center, 1520)
    if args.credit:
        lettering(mask, args.credit, args.font, 83, 480, 1460, 1)
    if args.style == "plain":
        return painted(mask, (255, 255, 255), (255, 255, 255))
    draw = ImageDraw.Draw(mask)
    for side in (1, -1):
        draw.polygon([(860 + 60*side, 351), (860 + 590*side, 353), (860 + 60*side, 355)], fill=220)
        star(draw, 860 + 625*side, 353, 11)
    for j in range(6):
        t = j * math.pi / 3
        def point(a, b):
            return (860 + a*math.sin(t) + b*math.cos(t), 353 + a*math.cos(t) - b*math.sin(t))
        draw.line([point(0, 0), point(39, 0)], 255, width=3)
        for side in (1, -1):
            draw.line([point(18, 0), point(29, 11*side)], 255, width=3)
    star(draw, 1580, 65, 21)
    star(draw, 1610, 100, 9)
    return painted(mask, (255, 253, 245), (255, 222, 173))


def lyric_layer(text, font, style):
    from PIL import Image, ImageDraw
    mask = Image.new("L", LYRICS)
    left, right, split = lettering(mask, text, font, 124, 128, 1540, 2)
    if style == "plain":
        return mask, left, right, split
    draw = ImageDraw.Draw(mask)
    for x, sign in ((left, -1), (right, 1)):
        star(draw, x + sign*61, 128, 16)
        star(draw, x + sign*94, 128, 6)
    return mask, left-96, right+96, split


def sweep(white, gold, left, right, split, a, b, pin, t):
    from PIL import Image
    start = pin if pin else a
    finish = b - min(230, (b-start)*.18)
    if pin is not None and t < start:
        x = left + (split-left)*(t-a)/(start-a)
    else:
        x0 = split if pin else left
        x = x0 + (right-x0)*min(1., (t-start)/(finish-start))
    ramp = Image.new("L", (LYRICS[0], 1))
    ramp.putdata([round(255 * ease(.5 + (x-u)/192)) for u in range(LYRICS[0])])
    return Image.composite(gold, white, ramp.resize(LYRICS, Image.Resampling.NEAREST))


def opacity(image, value):
    if value >= 1:
        return image.tobytes()
    frame = image.copy()
    frame.putalpha(image.getchannel("A").point(lambda n: round(n * value)))
    return frame.tobytes()


def render(args, total, cues):
    rate = float(args.fps)
    if args.title is not None:
        static = title_layer(args)
        for n in range(total):
            yield opacity(static, ease((total-n) / min(total, rate/6)))
        return
    blank = bytes(LYRICS[0] * LYRICS[1] * 4)
    tick = 0
    for i, (first, stop, text, a, b, pin) in enumerate(cues):
        for _ in range(tick, first):
            yield blank
        mask, left, right, split = lyric_layer(text, args.font, args.style)
        animated = args.style == "snow" or args.pins is not None
        if animated:
            white = painted(mask, (255, 255, 255), (231, 245, 255))
            gold = painted(mask, (255, 245, 209), (255, 212, 147))
        else:
            white = painted(mask, (255, 255, 255), (255, 255, 255))
        gap = i == len(cues)-1 or cues[i+1][0] > stop + rate * .16
        fade = min((b-a)*.3, 360 if gap else 85)
        for n in range(first, stop):
            # Exact cue boundaries (e.g. frame 24 at 24000/1001) must not round down.
            t = float(n * 1000 / args.fps)
            frame = sweep(white, gold, left, right, split, a, b, pin, t) if animated else white
            attack = 1 if first == 0 else .32 + .68*ease((t-a)/min(115, (b-a)*.25))
            yield opacity(frame, attack * ease((b-t)/fade))
        tick = stop
    for _ in range(tick, total):
        yield blank


def encode(args, size, count, cues):
    dest = args.output.resolve()
    if dest.exists() or args.output.is_symlink() or dest.suffix.lower() != ".mov":
        raise ValueError("Choose a new .mov path")
    with tempfile.TemporaryDirectory(dir=dest.parent) as scratch:
        path = Path(scratch) / "layer.mov"
        cmd = ["ffmpeg", "-nostdin", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
               "-video_size", "%dx%d" % size, "-framerate", str(args.fps), "-i", "-",
               "-pix_fmt", "argb", "-c:v", "qtrle", str(path)]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
            for data in render(args, count, cues):
                proc.stdin.write(data)
        if proc.returncode:
            raise ValueError("Layer encoding failed")
        info = json.loads(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "stream=pix_fmt,nb_frames,avg_frame_rate",
            "-of", "json", str(path)]))["streams"][0]
        if (info["pix_fmt"] != "argb" or int(info["nb_frames"]) != count
                or Fraction(info["avg_frame_rate"]) != args.fps):
            raise ValueError("Check alpha, frame rate or duration")
        os.link(path, dest)
        print(json.dumps(info))


def positive_fraction(text):
    try:
        value = Fraction(text)
    except (ValueError, ZeroDivisionError) as exc:
        raise argparse.ArgumentTypeError("Expected a positive number or fraction") from exc
    if value <= 0:
        raise argparse.ArgumentTypeError("Expected a positive number or fraction")
    return value


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("--font", required=True, type=Path)
    p.add_argument("--fps", required=True, type=positive_fraction)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--title")
    mode.add_argument("--srt", type=Path)
    p.add_argument("--style", choices=("plain", "snow"), default="plain",
                   help="Plain white by default. Snow adds ornaments, warm title and lyric sweep.")
    p.add_argument("--title-font", type=Path)
    p.add_argument("--credit", help="Complete credit line as displayed")
    p.add_argument("--seconds", type=positive_fraction)
    p.add_argument("--frames", type=int)
    p.add_argument("--pins", type=Path, help="Enable lyric sweep. Map cue numbers to first phrase break in ms (JSON).")
    args = p.parse_args()
    try:
        if args.srt:
            if not args.frames or args.frames < 1 or args.seconds is not None or args.credit or args.title_font:
                raise ValueError("Lyrics require --frames and no title options")
            pins = json.loads(args.pins.read_text(encoding="utf-8-sig")) if args.pins else {}
            if not isinstance(pins, dict):
                raise ValueError("Expected an object of cue numbers and milliseconds")
            cues = read_cues(args.srt, args.fps, args.frames, pins)
            encode(args, LYRICS, args.frames, cues)
        else:
            if not args.seconds or round(args.seconds * args.fps) < 1 or args.frames is not None or args.pins:
                raise ValueError("Titles require --seconds and no lyric options")
            encode(args, TITLE, round(args.seconds * args.fps), [])
    except (ImportError, OSError, ValueError, subprocess.CalledProcessError, ZeroDivisionError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
