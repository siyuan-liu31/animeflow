import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/jianying-anime-edit/scripts/motion.py"
spec = importlib.util.spec_from_file_location("motion", SCRIPT)
motion = importlib.util.module_from_spec(spec)
spec.loader.exec_module(motion)


def sample(n=10):
    return {
        "start": 8,
        "end": 8 + n,
        "peak": 4,
        "reversals": [],
        "speed": [1] * n,
        "progress": [i / (n - 1) for i in range(n)],
        "camera": [[0, 0, 0, 0]] + [[0.005, 0.001, 0.01, 1]] * (n - 1),
    }


class Transfer(unittest.TestCase):
    def test_equal_camera_residual_is_zero(self):
        plan = motion.transfer(sample(), sample(), 10, 60, "reference", "eye")
        self.assertEqual(plan["time"], [[i, i] for i in range(10)])
        for name, default in [("x", 0), ("y", 0), ("rotation", 0), ("zoom", 1)]:
            self.assertTrue(all(k[1] == default for k in plan[name]))
        self.assertEqual(plan["lag"], 1)

    def test_replay_and_impact(self):
        ref = sample()
        ref["progress"][3:6] = [0.65, 0.55, 0.4]
        with self.assertRaises(ValueError):
            motion.transfer(ref, sample(), 10, 60, "reference", "face")
        ref["reversals"] = [{"turn": 3, "end": 5, "returnTo": 2}]
        plan = motion.transfer(ref, sample(25), 10, 60, "impact", "face")
        self.assertGreater(plan["time"][3][1], plan["time"][5][1])
        self.assertEqual(plan["impact"], 3)
        self.assertEqual(plan["time"][-1], [9, 24])
        self.assertEqual(plan["track"], "face")
        self.assertEqual(plan["lag"], 1)

    def test_invalid_camera_and_peak(self):
        for key, value in (("peak", 10), ("peak", -1), ("camera", [[0, 0, 0, float("nan")]] * 10)):
            ref = dict(sample(), **{key: value})
            with self.assertRaises(ValueError):
                motion.transfer(ref, sample(), 10, 60, "impact", "auto")

    def test_bad_clock(self):
        for key, value in [("unstable", True), ("speed", []), ("progress", [0] * 9 + [float("nan")])]:
            ref = sample()
            ref[key] = value
            with self.assertRaises(ValueError):
                motion.transfer(ref, sample(), 10, 60, "off", "none")
        plan = motion.transfer(sample(), sample(), 24, 60, "off", "none")
        self.assertEqual(set(plan), {"time", "frames"})
        self.assertEqual(len(plan["time"]), 24)


if __name__ == "__main__":
    unittest.main()
