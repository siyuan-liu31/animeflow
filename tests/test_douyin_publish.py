"""Offline tests for the standalone skill. Never contact an account."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class Publishing(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.skill = Path(temp.name) / "douyin-publish"
        shutil.copytree(Path(__file__).resolve().parents[1] / "skills" / self.skill.name, self.skill)

    def invoke(self, *args, status=0):
        proc = subprocess.run([sys.executable, "-B", "scripts/plan.py", *args],
                              cwd=self.skill, capture_output=True, text=True)
        self.assertEqual(proc.returncode, status, proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        if status == 2:
            self.assertFalse(proc.stdout)
            return
        return json.loads(proc.stdout)

    def test_news_ready_any_time_including_weekends(self):
        for day, clock in (("2030-06-07", "06:37"), ("2030-06-08", "07:59"),
                           ("2030-06-09", "08:00"), ("2030-06-10", "10:15")):
            with self.subTest(day=day, clock=clock):
                plan = self.invoke("--daily-news", day, "--now", f"{day} {clock}",
                                   "--issue-state", "absent")
                self.assertEqual(plan["action"], "immediate")
                self.assertEqual(plan["edition"], day)
                self.assertNotIn("proposed", plan)

    def test_news_duplicate_unknown_and_wrong_day(self):
        args = ("--daily-news", "2030-06-07", "--now", "2030-06-07 06:50")
        self.assertEqual(self.invoke(*args, "--issue-state", "exists")["action"], "skip")
        self.assertEqual(self.invoke(*args, status=1)["action"], "verify")
        self.assertEqual(self.invoke(*args, "--issue-state", "unknown", status=1)["action"], "verify")
        for clock in ("2030-06-08 00:00", "2030-06-06 23:59"):
            plan = self.invoke("--daily-news", "2030-06-07", "--now", clock,
                               "--issue-state", "absent", status=1)
            self.assertEqual(plan["action"], "wrong_date")

    def test_news_does_not_mix_with_ordinary_scheduling(self):
        self.invoke("--count", "1", "--issue-state", "absent", status=2)
        for option in (("--count", "1"), ("--busy", "2030-06-07"), ("--weekday", "12:50"),
                       ("--hours", "2"), ("--days", "14"), ("--start", "2030-06-07")):
            self.invoke("--daily-news", "2030-06-07", "--issue-state", "absent", *option, status=2)

    def test_busy_dates_and_weekday_fallback(self):
        plan = self.invoke("--now", "2030-06-07 11:00", "--count", "3", "--busy", "2030-06-08")
        self.assertEqual(plan["proposed"], ["2030-06-07 17:50", "2030-06-09 10:50", "2030-06-10 12:50"])
        self.assertEqual(plan["unscheduled"], 0)

    def test_one_post_per_day_and_priority(self):
        plan = self.invoke("--now", "2030-06-06 08:00", "--start", "2030-06-07", "--count", "3",
                           "--weekday", "17:50", "--weekday", "12:50", "--weekend", "09:15")
        self.assertEqual(plan["proposed"], ["2030-06-07 17:50", "2030-06-08 09:15", "2030-06-09 09:15"])

    def test_window_does_not_overflow(self):
        plan = self.invoke("--now", "2030-06-07 10:50", "--days", "1", "--count", "3", status=1)
        self.assertEqual(plan["proposed"], ["2030-06-07 12:50", "2030-06-08 10:50"])
        self.assertEqual(plan["unscheduled"], 1)
        plan = self.invoke("--now", "2030-06-07 15:51", "--days", "1", "--busy", "2030-06-08",
                           "--count", "1", status=1)
        self.assertEqual(plan["proposed"], [])

    def example(self, file):
        text = (self.skill / file).read_text(encoding="utf-8")
        return json.loads(text.split("```json\n")[1].split("```")[0])[0]

    def test_documented_posts(self):
        post = self.example("SKILL.md")
        self.assertEqual(post, self.example("SKILL.zh-CN.md"))
        (self.skill / "posts.json").write_text(json.dumps([post]), encoding="utf-8")
        plan = self.invoke("--check", "posts.json", "--now", "2030-06-07 11:00")
        self.assertEqual(plan["proposed"], ["2030-06-07 17:50"])

    def test_reject_invalid_post_before_returning_any_slots(self):
        post = self.example("SKILL.md")
        tags = post["tags"]
        for patch in ({"tags": tags[:-1]}, {"tags": tags + ["#extra"]},
                      {"tags": tags[:-2] + ["#Title", "#title"]}, {"tags": ["#extra"] + tags[1:]},
                      {"tags": tags[:-1] + ["#two words"]}, {"summary": " "},
                      {"summary": "文" * 201}, {"title": "字" * 31}, {"chapters": []},
                      {"chapters": [[1, "标题", "正文"]]}, {"chapters": [[0, "标题", ""]]},
                      {"chapters": [[False, "标题", "正文"]]}, {"chapters": [[0, "字" * 13, "正文"]]},
                      {"chapters": [[0, "标题", "文" * 101]]}, {"duration_seconds": 38},
                      {"chapters": post["chapters"] + [[38, "重复", "正文"]]}):
            with self.subTest(patch=patch):
                (self.skill / "posts.json").write_text(json.dumps([post, post | patch]), encoding="utf-8")
                self.invoke("--check", "posts.json", status=2)
