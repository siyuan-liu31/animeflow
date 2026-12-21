# Picture boundaries

Use confirmed cuts only. Keep syllables, beats and gesture markers in a separate cue sheet. For a constant-rate edit, save this as `markers.json` in a working directory.

```json
{"fps":"30000/1001","cuts_ms":[0,601,1702,2102]}
```

From the skill folder run [markers_to_plan.py](../scripts/markers_to_plan.py) with fresh output paths.

```sh
python3 scripts/markers_to_plan.py markers.json plan.json
```

Expected boundaries are 0, 18, 51 and 63. The final value is exclusive. Each absolute timestamp rounds independently to the nearest frame, ties to even. Keep exact frame numbers when available. Resolve a missing zero, out-of-order timestamps, collapsed cuts or output collisions before proceeding.

From the full repository use `python3 skills/jianying-anime-edit/scripts/timeline.py plan.json --table` and optionally replace `--table` with `--movie review.mp4` to check the export. Listen for the gesture on the actual syllable.
