"""Small offline tests, no anime library, Jianying install or media required."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

SCRIPTS = Path(__file__).resolve().parents[1]/"skills"/"jianying-anime-edit"/"scripts"


class EditSkillTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def tool(self, script, *args, ok=True):
        result = subprocess.run([sys.executable, SCRIPTS / (script + ".py"), *args],
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result.stdout

    def test_inventory_portable_mapping(self):
        for folder in ("a", "b"):
            sub = self.root/"media"/folder
            sub.mkdir(parents=True)
            (sub/"01.MP4").touch()
        (self.root/"data.csv").write_text(
            "视频位置,人名\na/01.MP4,甲\nb\\01.MP4,乙\n../data.csv,丙\nmissing,丁\n",
            encoding="utf-8-sig")
        self.tool("inventory", "data.csv", "--map", "path=视频位置", "--map", "subject=人名",
                  "--root", "media", "-o", "rows.jsonl")
        rows = [json.loads(x) for x in (self.root/"rows.jsonl").read_text().splitlines()]
        self.assertEqual([x["status"] for x in rows], ["ok","ok","unresolved","unresolved"])
        self.assertEqual(rows[0]["subject"], "甲")
        self.assertNotEqual(rows[0]["file_key"],rows[1]["file_key"])
        self.tool("inventory","media","--match","^b/","-o","filtered.jsonl")
        self.assertEqual(json.loads((self.root/"filtered.jsonl").read_text())["file_key"],rows[1]["file_key"])

    def test_timing_fractional_fps(self):
        plan = self.root/"plan.json"
        plan.write_text(json.dumps({"fps":"30000/1001","cuts":list(range(301))}))
        lines = self.tool("timeline",plan,"--table").splitlines()[1:]
        self.assertEqual(sum(int(line.split()[-1]) for line in lines),10_010_000)
        for bad in ([0,5,5,10],[0,8,6],[2,8],[0,1.5]):
            plan.write_text(json.dumps({"fps":24,"cuts":bad}))
            self.tool("timeline",plan,ok=False)

    def test_cut_drift_and_missing_resource(self):
        plan = self.root/"plan.json"
        plan.write_text(json.dumps({"fps":25,"cuts":[0,6,25]}))
        for boundary, media, valid in [(240000,True,True),(280000,True,False),(240000,False,False)]:
            segs = [{"target_timerange":{"start":a,"duration":b-a}}
                    for a,b in [(0,boundary),(boundary,1000000)]]
            data = {"fps":25, "duration":1000000, "tracks":[{"type":"video","segments":segs}],
                    "materials":{"videos":[{"path":"Resources/a.mp4"}]}}
            with ZipFile(self.root/"demo.zip","w") as z:
                z.writestr("draft_info.json",json.dumps(data))
                if media:
                    z.writestr("Resources/a.mp4",b"example")
            self.tool("timeline",plan,"--draft","demo.zip",ok=valid)


    def test_native_trim(self):
        from shutil import which
        if not which("ffmpeg") or not which("ffprobe"):
            self.skipTest("FFmpeg required")
        def make(name, width, offset=0):
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            "testsrc2=size=128x72:rate=10:duration=1", "-vf",
                            f"trim=start_frame={offset},setpts=PTS-STARTPTS,scale={width}:-2",
                            "-c:v", "ffv1", name], cwd=self.root, check=True)
        make("original.mkv", 128)
        make("trim.mkv", 128, 2)
        make("proxy.mkv", 64, 2)
        make("wrong.mkv", 128, 1)
        make("native-low.mkv", 64)
        args = ["--start", "0.2", "--frames", "8"]
        report = self.tool("check_native", "original.mkv", "trim.mkv", *args, "--graded", "trim.mkv")
        self.assertEqual(json.loads(report)["width"], 128)
        self.tool("check_native", "native-low.mkv", "proxy.mkv", *args)
        self.tool("check_native", "original.mkv", "proxy.mkv", *args, ok=False)
        self.tool("check_native", "original.mkv", "trim.mkv", *args, "--graded", "proxy.mkv", ok=False)
        self.tool("check_native", "original.mkv", "trim.mkv", "--start", "0", "--frames", "8", ok=False)
        self.tool("check_native", "original.mkv", "wrong.mkv", *args, ok=False)
        self.tool("check_native", "missing.mkv", "trim.mkv", *args, ok=False)

    def test_impact_example_and_distinct_guides(self):
        import csv
        import re
        skill = SCRIPTS.parent
        for entry in skill.glob("SKILL*.md"):
            text = entry.read_text()
            paths = set()
            for style in ("唯美卡点流", "立体冲击流", "情绪剧情流", "动态漫画流"):
                row, = [line for line in text.splitlines() if line.startswith("| " + style)]
                links = re.findall(r"\]\((references/[^)]+)\)", row)
                self.assertTrue(links)
                self.assertEqual({link.split(".")[0] for link in links},
                                 {"references/" + {"唯美卡点流": "beauty", "立体冲击流": "impact",
                                                   "情绪剧情流": "story", "动态漫画流": "manga"}[style]})
                paths.add(links[0].split(".")[0])
                for link in links:
                    doc = (skill/link).read_text()
                    self.assertNotRegex(doc, r"\]\((?:references/)?(?:impact|beauty|manga|story)\.")
                    if style == "立体冲击流":
                        example = doc.split("```json\n")[1].split("```")[0]
                        (self.root/"plan.json").write_text(example)
                        out = entry.stem + "-" + Path(link).stem + ".csv"
                        result = json.loads(self.tool("impact_curve", "plan.json", out))
                        self.assertEqual(result["hits"][0]["local"], 6)
                        with (self.root/out).open() as f:
                            rows = list(csv.DictReader(f))
                        self.assertEqual([int(r["output_frame"]) for r in rows], list(range(15)))
                        y = [float(r["source_frame"]) for r in rows]
                        self.assertEqual(y, sorted(y))
                        self.assertEqual(y[6:8], [15,15])
                        self.tool("impact_curve", "plan.json", out, ok=False)
            self.assertEqual(len(paths), 4)

    def test_impact_fractional_rate_and_invalid_keys(self):
        plan = dict(fps="30000/1001", source_frames=40,
                    keys=[[29,4.6],[30,5],[31,5],[36,18]], hits=[[1.001,5],[1.2012,18]])
        file = self.root/"shot.json"
        file.write_text(json.dumps(plan))
        hits = json.loads(self.tool("impact_curve", file, "curve.csv"))["hits"]
        self.assertEqual([h["frame"] for h in hits], [30,36])
        self.assertEqual(hits[0]["first_nearest"],29)
        for change in [dict(hits=[[1.001,4]]), dict(keys=[[29,6],[30,5]]),
                       dict(keys=[[29,0],[30,5],[30,8]]), dict(source_frames=18),
                       dict(hits=[[1.5,5]]), dict(fps=0)]:
            file.write_text(json.dumps({**plan, **change}))
            self.tool("impact_curve", file, "bad.csv", ok=False)
            self.assertFalse((self.root/"bad.csv").exists())

    def test_impact_ties_and_decimal_tail(self):
        import csv
        plan = dict(fps=30, source_frames=4, keys=[[0,0],[2,1],[4,2],[5,2.0000000006],
                                                  [6,2.0000000007]], hits=[[0,0],["1/15",1]])
        file = self.root/"shot.json"
        file.write_text(json.dumps(plan))
        report = json.loads(self.tool("impact_curve", file, "out.csv"))
        with (self.root/"out.csv").open() as f:
            y = [float(row["source_frame"]) for row in csv.DictReader(f)]
        self.assertEqual(y, sorted(y))
        self.assertEqual(y[1], 0.5)
        self.assertEqual(report["hits"][1]["first_nearest"], 1)
        self.assertEqual(report["hits"][1]["first_strict"], 2)
        self.assertEqual(report["hits"][0]["first_strict"], 0)

    def test_impact_rejects_malformed_pairs(self):
        file = self.root/"shot.json"
        for bad in [{"hits": [{"0": 0, "1": 1}]}, {"hits": [[0]]},
                    {"keys": [[0,0], [4,1], [8,True]]}, {"hits": [[0,False]]},
                    {"keys": [[0,0], [1000000,1]]}]:
            plan = dict(fps=30, source_frames=10, keys=[[0,0],[4,1]], hits=[[0,0]])
            file.write_text(json.dumps({**plan, **bad}))
            self.tool("impact_curve", file, "bad.csv", ok=False)
            self.assertFalse((self.root/"bad.csv").exists())

if __name__ == "__main__":
    unittest.main()
