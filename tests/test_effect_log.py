import runpy
import tempfile
import unittest
from pathlib import Path

log = runpy.run_path(
    str(Path(__file__).parents[1] / "skills/jianying-anime-edit/scripts/effect_log.py")
)


class EffectLog(unittest.TestCase):
    def test_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            row = {
                "effect": "mirror",
                "scene": "turn",
                "version": "test",
                "frames": "10:39",
                "issue": "hold",
                "change": "retime",
                "tool": "fx",
                "evidence": "frame check",
                "status": "tested",
            }
            log["record"](root, row)
            log["record"](root, row)
            self.assertEqual(len(log["recent"](root, scene="turn")), 1)
            self.assertEqual(log["recent"](root, effect="pull"), [])
            with self.assertRaises(ValueError):
                log["record"](root, dict(row, status="approved"))
            with self.assertRaises(ValueError):
                log["record"](root, dict(row, frames="20:2"))
            log["record"](root, dict(row, status="rejected", feedback="too fast"))
            self.assertEqual(len(log["recent"](root)), 2)
