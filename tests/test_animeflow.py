"""Synthetic local fixtures for module hand-off and release checks."""
import csv
import json
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
RETIME = ROOT / "skills/anime-recap/scripts/retime_subtitles.py"
MARKERS = ROOT / "skills/anime-mv/scripts/markers_to_plan.py"
MV_TEXT = ROOT / "skills/anime-mv/scripts/mv_text.py"
SHOT_CURVE = ROOT / "skills/anime-mv/scripts/shot_curve.py"
FRAMES = ROOT / "skills/jianying-anime-edit/scripts/timeline.py"
CHECK = ROOT / "shared/check_delivery.py"


class Workflow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)

    def invoke(self, script, *args, ok=True):
        result = subprocess.run([sys.executable, "-B", str(script), *args],
                                cwd=self.work, text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def write(self, path, data):
        (self.work / path).write_text(data if isinstance(data, str) else json.dumps(data),
                                      encoding="utf-8")

    def test_modules_together(self):
        self.write("boundaries.json", {"fps":"30000/1001","cuts_ms":[0,601,1702,2102]})
        self.invoke(MARKERS, "boundaries.json", "plan.json")
        self.assertEqual(json.loads((self.work / "plan.json").read_text())["cuts"], [0,18,51,63])
        self.assertIn("2102100", self.invoke(FRAMES, "plan.json"))
        self.write("source.srt", "1\n00:00:00,100 --> 00:00:01,501\n等一下\n")
        self.write("map.json", [{"source":"source.srt","source_start_ms":501,"source_end_ms":2501,
                                 "timeline_start_ms":600,"timeline_end_ms":1600}])
        self.invoke(RETIME, "map.json", "out.srt", "--require-cues")
        self.write("required.srt", "1\n00:00:00,600 --> 00:00:01,100\n等 一下\n")
        self.assertIn("required=1", self.invoke(CHECK, "plan.json", "out.srt", "--required", "required.srt"))
        for tool, src, dst in [(RETIME,"map.json","out.srt"), (MARKERS,"boundaries.json","plan.json")]:
            original = (self.work / dst).read_bytes()
            self.invoke(tool, src, dst, ok=False)
            self.assertEqual(original, (self.work / dst).read_bytes())

    def test_legacy_and_missing(self):
        self.write("source.srt","1\n00:00:00,200 --> 00:00:00,800\n走吧\n")
        clip = {"source":"source.srt","source_start_ms":300,"source_end_ms":500,"timeline_start_ms":900}
        self.write("map.json", [clip, dict(clip, source_start_ms=800, source_end_ms=900)])
        self.invoke(RETIME,"map.json","strict.srt","--require-cues",ok=False)
        self.assertFalse((self.work / "strict.srt").exists())
        out = self.invoke(RETIME,"map.json","legacy.srt")
        self.assertEqual(json.loads(out)["clips_without_cues"], [2])
        self.assertIn("00:00:00,900 --> 00:00:01,100", (self.work/"legacy.srt").read_text())

    def test_missing_duplicate_and_timing(self):
        self.write("p.json", {"fps":30,"cuts":[0,60]})
        line = "1\n00:00:00,500 --> 00:00:00,800\n好\n"
        self.write("track.srt",line)
        for required in [line.replace("好","等等"), line+"\n"+line, line.replace("500","600")]:
            self.write("required.srt",required)
            self.invoke(CHECK,"p.json","track.srt","--required","required.srt",ok=False)
        for bad in [line+"\n"+line, "", line.replace("00,800","02,100")]:
            self.write("track.srt",bad)
            self.invoke(CHECK,"p.json","track.srt",ok=False)

    def test_bad_boundaries(self):
        for marks in [[0,1,90], [0,90,75], [False,900], [25,90], [0,1.5], [0]]:
            self.write("m.json",{"fps":30,"cuts_ms":marks})
            self.invoke(MARKERS,"m.json","out.json",ok=False)
            self.assertFalse((self.work / "out.json").exists())

    def test_compact_before_interpolating_without_crossing_cuts(self):
        shots = [
            {"source": "甲", "in": 20, "out": 25, "drop": [21], "end": 7,
             "anchors": [[2, 22], [4, 22]]},
            {"source": "乙", "in": 8, "out": 10, "end": 10},
            {"source": "丙", "in": 2, "out": 3, "end": 11},
        ]
        self.write("shots.json", {"fps": 60, "shots": shots})
        info = json.loads(self.invoke(SHOT_CURVE, "shots.json", "mapped"))
        self.assertEqual((info["frames"], info["kept"], info["excluded"]), (11, 7, 1))

        def rows(name):
            with (self.work / "mapped" / (name + ".csv")).open(encoding="utf-8") as f:
                return list(csv.DictReader(f))

        kept = rows("keep")
        self.assertEqual([int(k["original"]) for k in kept], [20, 22, 23, 24, 8, 9, 2])
        positions = [float(c["source_frame"]) for c in rows("curve")]
        self.assertEqual(positions, [0, .5, 1, 1, 1, 2, 3, 4, 4.5, 5, 6])
        trace = rows("trace")
        self.assertEqual([int(t["output_frame"]) for t in trace], list(range(11)))
        self.assertEqual((trace[1]["original_left"], trace[1]["original_right"]), ("20", "22"))
        self.assertEqual((trace[6]["original_right"], trace[7]["original_left"]), ("24", "8"))
        self.invoke(SHOT_CURVE, "shots.json", "mapped", ok=False)
        self.assertEqual(rows("keep"), kept)

    def test_invalid_compaction_fails_before_output(self):
        for change in [{"drop": [0, 0]}, {"drop": [0, 1, 2]}, {"drop": [3]},
                       {"drop": [1], "anchors": [[2, 1]]}, {"anchors": [[3, 2], [4, 1]]},
                       {"anchors": [[5, 2]]}, {"end": 1}, {"end": True}]:
            shot = {"source": "x", "in": 0, "out": 3, "end": 6, **change}
            self.write("shots.json", {"fps": "60000/1001", "shots": [shot]})
            self.invoke(SHOT_CURVE, "shots.json", "mapped", ok=False)
            self.assertFalse((self.work / "mapped").exists())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_packing_matches_native_frames_and_rejects_wrong_input_length(self):
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                        "testsrc2=size=128x72:rate=25", "-frames:v", "9", "-color_range", "tv",
                        "-colorspace", "bt709", "-c:v", "ffv1", "graded.mkv"],
                       cwd=self.work, check=True)
        config = {"fps": 60, "shots": [
            {"source": "a", "in": 20, "out": 25, "end": 12, "drop": [21]},
            {"source": "b", "in": 7, "out": 11, "end": 21, "drop": [9]}]}
        self.write("m.json", config)
        info = json.loads(self.invoke(SHOT_CURVE, "m.json", "out", "--graded", "graded.mkv"))
        self.assertTrue(info["packed_verified"])
        self.assertEqual(info["kept"], 7)

        def decode(path):
            data = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path,
                                            "-f", "rawvideo", "-"], cwd=self.work)
            size = 128 * 72 * 3 // 2
            return [data[i:i + size] for i in range(0, len(data), size)]

        original = decode("graded.mkv")
        self.assertEqual(decode("out/packed.mp4"), [original[i] for i in (0, 2, 3, 4, 5, 6, 8)])
        config["shots"][1]["out"] = 12
        self.write("m.json", config)
        self.invoke(SHOT_CURVE, "m.json", "bad", "--graded", "graded.mkv", ok=False)
        self.assertFalse((self.work / "bad").exists())
        self.invoke(SHOT_CURVE, "m.json", "bad")
        self.assertTrue((self.work / "bad/curve.csv").is_file())

    def test_invalid_text_rates_report_usage_errors(self):
        for fps in ("1/0", "0", "-1"):
            self.invoke(MV_TEXT, "bad.mov", "--fps", fps, "--title", "Test",
                        "--seconds", "1", "--font", "stub.ttf", ok=False)
        self.assertFalse((self.work / "bad.mov").exists())

    def test_music_cues_use_frame_starts_and_phrase_times(self):
        from fractions import Fraction
        load = runpy.run_path(str(MV_TEXT))["read_cues"]
        self.write("line.srt", "\ufeff1\n00:00:00,000 --> 00:00:00,100\nA B\n\n"
                               "2\n00:00:00,101 --> 00:00:01,001\nC\n")
        cues = load(self.work/"line.srt", Fraction(30000, 1001), 30, {"1": 45})
        self.assertEqual(cues, [(0, 3, "A B", 0, 100, 45), (4, 30, "C", 101, 1001, None)])
        for pins in ({"1": 100}, {"1": False}, {"3": 40}, {"2": 330}):
            with self.assertRaises(ValueError):
                load(self.work/"line.srt", Fraction(30000, 1001), 30, pins)

    def test_music_rejects_bad_cues_before_encoding(self):
        for tail in ("00:00:00,400 --> 00:00:00,510", "00:00:00,501 --> 00:00:00,502",
                     "00:00:00,510 --> 00:00:01,001", "00:00:00,510 --> 00:00:00,800\nextra"):
            self.write("bad.srt", "1\n00:00:00,000 --> 00:00:00,500\nA\n\n2\n" + tail + "\nB\n")
            self.invoke(MV_TEXT, "bad.mov", "--fps", "60", "--frames", "60", "--srt", "bad.srt",
                        "--font", "stub.ttf", ok=False)
            self.assertFalse((self.work/"bad.mov").exists())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_transparent_layers_and_zero_pickup(self):
        try:
            from PIL import ImageFont
            font = ImageFont.load_default(size=20).font_bytes
        except (ImportError, TypeError, AttributeError):
            self.skipTest("Needs Pillow with bundled scalable font")
        (self.work/"font.ttf").write_bytes(font)
        opts = ["--fps", "30000/1001", "--font", "font.ttf"]
        self.write("lyric.srt", "1\n00:00:00,000 --> 00:00:00,300\nA B\n")
        self.write("pins.json", {"1": 140})
        self.invoke(MV_TEXT, "line.mov", "--srt", "lyric.srt", "--frames", "12",
                    "--pins", "pins.json", *opts)
        self.invoke(MV_TEXT, "title.mov", "--title", "Title", "--credit", "Artist",
                    "--seconds", "1", *opts)
        for file, count in (("line.mov", 12), ("title.mov", 30)):
            stream = json.loads(subprocess.check_output([
                "ffprobe", "-v", "error", "-show_streams", "-of", "json", file],
                cwd=self.work))["streams"]
            self.assertEqual(len(stream), 1)
            self.assertEqual(stream[0]["avg_frame_rate"], "30000/1001")
            self.assertEqual(int(stream[0]["nb_frames"]), count)
            raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", file, "-vf",
                                           "alphaextract,scale=180:32", "-pix_fmt", "gray",
                                           "-f", "rawvideo", "-"], cwd=self.work)
            stride = 180*32
            levels = [max(raw[i:i+stride]) for i in range(0, len(raw), stride)]
            self.assertEqual(len(levels), count)
            self.assertGreater(levels[0], 150)
            self.assertEqual(levels[:3], [levels[0]] * 3)
            self.assertLess(levels[-1], levels[0])
            if file == "line.mov":
                self.assertEqual(levels[-3:], [0]*3)
        original = (self.work/"title.mov").read_bytes()
        self.invoke(MV_TEXT, "title.mov", "--title", "Other", "--seconds", "1", *opts, ok=False)
        self.assertEqual((self.work/"title.mov").read_bytes(), original)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_music_default_text_is_neutral_and_snow_is_optional(self):
        try:
            from PIL import ImageFont
            font = ImageFont.load_default(size=20).font_bytes
        except (ImportError, TypeError, AttributeError):
            self.skipTest("Needs Pillow with bundled scalable font")
        (self.work/"font.ttf").write_bytes(font)
        self.write("line.srt", "1\n00:00:00,000 --> 00:00:01,000\nTwo words\n")
        self.write("pins.json", {"1": 350})

        def preview(name, *args):
            self.invoke(MV_TEXT, name, "--fps", "8", "--font", "font.ttf", *args)
            return subprocess.check_output([
                "ffmpeg", "-v", "error", "-i", name, "-vf",
                "select=eq(n\\,0)+eq(n\\,4),scale=240:-1",
                "-fps_mode", "passthrough", "-pix_fmt", "rgba", "-f", "rawvideo", "-"], cwd=self.work)

        title = ("--title", "Title", "--credit", "Artist", "--seconds", "1")
        lyrics = ("--srt", "line.srt", "--frames", "8")
        plain = preview("plain.mov", *lyrics)
        self.assertEqual(plain[:len(plain)//2], plain[len(plain)//2:])
        pinned = preview("pinned.mov", *lyrics, "--pins", "pins.json")
        self.assertNotEqual(pinned[:len(pinned)//2], pinned[len(pinned)//2:])
        for case, opts in (("title", title), ("lyrics", lyrics)):
            with self.subTest(layer=case):
                regular = preview("default-" + case + ".mov", *opts)
                snow = preview("snow-" + case + ".mov", *opts, "--style", "snow")
                self.assertGreater(sum(snow[3::4]), sum(regular[3::4]))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_sweep_on_fractional_fps_boundary(self):
        try:
            from PIL import ImageFont
            font = ImageFont.load_default(size=20).font_bytes
        except (ImportError, TypeError, AttributeError):
            self.skipTest("Needs Pillow with bundled scalable font")
        (self.work / "font.ttf").write_bytes(font)
        self.write("edge.srt", "1\n00:00:01,001 --> 00:00:01,080\nTwo words\n")
        self.invoke(MV_TEXT, "edge.mov", "--fps", "24000/1001", "--font", "font.ttf",
                    "--srt", "edge.srt", "--frames", "26", "--style", "snow")
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", "edge.mov",
            "-vf", "select=between(n\\,23\\,24),alphaextract,scale=90:16",
            "-fps_mode", "passthrough", "-pix_fmt", "gray", "-f", "rawvideo", "-"], cwd=self.work)
        self.assertEqual(len(raw), 2*90*16)
        self.assertEqual(sum(raw[:90*16]), 0)
        self.assertGreater(sum(raw[90*16:]), 0)

    def test_daily_news_skill_installs_without_other_skills(self):
        source = ROOT / "skills/anime-news-daily"
        install = (self.work / ".agents/skills/anime-news-daily").resolve()
        shutil.copytree(source, install)
        references = set()
        for document in install.rglob("*.md"):
            for target in re.findall(r"\]\(([^)]+)\)", document.read_text(encoding="utf-8")):
                href = target.split("#", 1)[0]
                if "://" in href or not href:
                    continue
                destination = (document.parent / href).resolve()
                self.assertTrue(destination.is_relative_to(install), target)
                self.assertTrue(destination.is_file(), target)
                references.add(destination.relative_to(install).as_posix())
        self.assertEqual(references, {f"references/{doc}{lang}.md"
                                     for doc in ("editorial", "delivery")
                                     for lang in ("", ".zh-CN")})

    def test_bilingual_skill_installations(self):
        for skill in (ROOT / "skills").iterdir():
            if not skill.is_dir():
                continue
            with self.subTest(skill=skill.name):
                entry = skill / "SKILL.md"
                self.assertIn("name: " + skill.name, entry.read_text(encoding="utf-8"))
                self.assertEqual(list(skill.rglob("SKILL.md")), [entry])
                for path in (entry, *(skill / "references").glob("*.md")):
                    if ".zh-CN." in path.name:
                        continue
                    for doc in (path, path.with_suffix(".zh-CN.md")):
                        text = doc.read_text(encoding="utf-8")
                        self.assertTrue(text.strip())
                        for link in re.findall(r"\]\(([^)]+)\)", text):
                            local = link.partition("#")[0]
                            if not local or "://" in local:
                                continue
                            target = (doc.parent / local).resolve()
                            self.assertTrue(target.is_relative_to(skill.resolve()), link)
                            self.assertTrue(target.is_file(), link)

    def test_localized_examples_agree(self):
        def example(name, language, fence):
            doc = ROOT / "skills" / (name + language + ".md")
            return doc.read_text(encoding="utf-8").split("```" + fence + "\n", 1)[1].split("```", 1)[0]

        versions = []
        for lang in ("", ".zh-CN"):
            marker = example("anime-mv/references/markers", lang, "json")
            self.write("example.json", marker)
            output = "example" + lang + ".json.out"
            self.invoke(MARKERS, "example.json", output)
            cuts = json.loads((self.work / output).read_text())["cuts"]
            self.assertEqual(cuts, [0, 18, 51, 63])
            csv = example("jianying-anime-edit/references/speed", lang, "csv")
            self.assertIn("10,44.236218", csv.splitlines())
            versions.append(csv)
        self.assertEqual(*versions)

    def test_editor_routing(self):
        for name in ("anime-mv", "anime-recap", "anime-news-daily", "jianying-anime-edit"):
            for lang in ("", ".zh-CN"):
                s = (ROOT / "skills" / name / ("SKILL" + lang + ".md")).read_text()
                self.assertIn("vcut editor", s)
                self.assertIn("vcut help timeline", s)
                self.assertNotIn("vcut help all", s)
        for lang in ("", ".zh-CN"):
            s = (ROOT / "skills" / "douyin-publish" / ("SKILL" + lang + ".md")).read_text()
            self.assertNotIn("has standing authorization", s)
            self.assertNotIn("已获长期授权", s)

    def test_daily_grant(self):
        from datetime import datetime, timedelta, timezone
        import os
        path = self.work / ".config/animeflow/douyin-daily.json"
        path.parent.mkdir(parents=True)
        today = str(datetime.now(timezone(timedelta(hours=8))).date())
        def run(action, observed="task-x\naccount-y\n", state="absent"):
            cmd = [sys.executable, "-B", str(ROOT/"skills/douyin-publish/scripts/plan.py"),
                   "--daily-news", today, "--issue-state", state, "--unattended"]
            result = subprocess.run(cmd, text=True, input=observed, capture_output=True,
                                    env=dict(os.environ, HOME=str(self.work), USERPROFILE=str(self.work)))
            self.assertEqual(result.returncode, int(action == "verify"), result.stderr)
            self.assertEqual(json.loads(result.stdout)["action"], action)
            self.assertNotIn("account-y", result.stdout + result.stderr)
        run("verify")
        grant = dict(enabled=True, scope="douyin.daily-news", task="task-x", account="account-y")
        path.write_text(json.dumps(grant))
        path.chmod(0o600)
        run("immediate")
        run("skip", state="exists")
        run("verify", state="unknown")
        for observed in ("", "task-x\n", "task-x\nwrong\n", "other\naccount-y\n"):
            run("verify", observed)
        if os.name == "posix":
            path.chmod(0o644)
            run("verify")
            path.chmod(0o600)
        for content in ("{", "[]", json.dumps(dict(grant, enabled=False)), json.dumps(dict(grant, scope="other"))):
            path.write_text(content)
            run("verify")

    def test_release_filters(self):
        release = runpy.run_path(str(ROOT/"tools/check_release.py"))
        check = release["inspect"]
        for sample in ["/"+"Users/example/demo", "gh"+"p_"+"x"*32, "api_"+"key="+"abc"*9,
                       "?"+"projectId="+"demo", "https://www.libtv."+"com/canvas",
                       "x\x00y", "Authorization"+": Bearer "+"x"*24]:
            self.assertTrue(check("README.md",sample.encode()),sample)
        for bad in ("已获长期授权", "has standing authorization", "用已登录的「demo」账号",
                    "unattended publishing to sample"):
            self.assertTrue(check("skills/douyin-publish/SKILL.md", bad.encode()))
        self.assertTrue(check(release["PREVIEW"],b"changed"))
        self.assertFalse(check("README.md",b"Portable guide"))


if __name__ == "__main__":
    unittest.main()
