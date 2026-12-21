"""Synthetic local fixtures for module hand-off and release checks."""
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

    def test_release_filters(self):
        release = runpy.run_path(str(ROOT/"tools/check_release.py"))
        check = release["inspect"]
        for sample in ["/"+"Users/example/demo", "gh"+"p_"+"x"*32, "api_"+"key="+"abc"*9,
                       "?"+"projectId="+"demo", "https://www.libtv."+"com/canvas",
                       "x\x00y", "Authorization"+": Bearer "+"x"*24]:
            self.assertTrue(check("README.md",sample.encode()),sample)
        self.assertTrue(check(release["PREVIEW"],b"changed"))
        self.assertFalse(check("README.md",b"Portable guide"))


if __name__ == "__main__":
    unittest.main()
