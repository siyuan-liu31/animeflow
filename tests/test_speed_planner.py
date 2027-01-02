"""Numerical coverage for the optional native speed planner (no editor or media IO)."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

PATH = Path(__file__).resolve().parents[1] / "skills" / "jianying-anime-edit" / "scripts" / "speed_planner.py"
spec = importlib.util.spec_from_file_location("speed_planner", PATH)
planner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(planner)

class TestSpeedPlanner(unittest.TestCase):
    def test_two_coordinate_systems_close(self):
        for basis in ("target", "source"):
            for source, target in ((500000, 800000), (1200000, 600000), (1000000, 1000000)):
                points, error = planner.solve(source, target, planner.PRESETS["fast-slow"], basis)
                self.assertLessEqual(abs(error), 500)
                self.assertGreater(points[0][1], points[-1][1])
                self.assertAlmostEqual(planner.sample_source(points, basis, source, target, target), source, delta=500)
    def test_preserves_cumulative_cut_grid(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)
            original = path / "in.json"
            original.write_text(json.dumps({"canvas":{"fps":60},"clips":[{"path":f"{i}.mp4","duration":0.033333333,"speed_plan":{"source_duration":0.02,"preset":"linear"}} for i in range(30)]}), encoding="utf-8")
            report = planner.prepare(original, path / "out.json", path / "report.json", "target")
            self.assertEqual(report["clips"][-1]["target_start_frame"],58)
            self.assertEqual(report["clips"][-1]["target_end_frame"],60)
            for a,b in zip(report["clips"],report["clips"][1:]):
                self.assertEqual(a["target_start_us"]+a["target_duration_us"],b["target_start_us"])
            with self.assertRaises(ValueError):
                planner.prepare(original, path / "out.json", path / "report.json", "target")
    def test_nonpositive_and_bad_grid_refused(self):
        for points in ([(0,1),(1,0)],[(0,1),(.5,2),(.5,1),(1,1)]):
            with self.assertRaises(ValueError):
                planner.solve(500000,800000,points,"target")
    def test_anchor_violation_refused(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)
            original=path/"in.json"
            original.write_text(json.dumps({"clips":[{"path":"clip.mp4","duration":0.8,"speed_plan":{"source_duration":0.5,"preset":"linear","anchors":[{"target_offset":0.4,"source_offset":0.01,"tolerance_frames":1}]}}]}),encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"锚点偏差"):
                planner.prepare(original,path/"out.json",path/"report.json","target")
            self.assertFalse((path/"out.json").exists())
if __name__=="__main__":
    unittest.main()
