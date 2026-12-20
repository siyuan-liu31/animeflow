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

if __name__ == "__main__":
    unittest.main()
