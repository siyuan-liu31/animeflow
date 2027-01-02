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

## Native frame selection and interpolation

Use after picture lock. At 60 fps these shots occupy frames 0–11 and 12–17. Source A frame 21 is a confirmed redundant exposure. Source frame 23 carries the accent at output frame 7. The numbers are illustrative.

```json
{"fps":60,"shots":[
  {"source":"A","in":20,"out":26,"drop":[21],"end":12,"anchors":[[7,23]]},
  {"source":"B","in":4,"out":7,"end":18}
]}
```

1. Resolve each approved shot back to its original. Use zero-based, half-open frame ranges. Record the source ID, original in/out and absolute exclusive delivery end. Convert master timestamps independently to avoid accumulated rounding. Cover the audio tail. Verify native dimensions, timestamps and frame rate. Compare decoded hashes of each lossless trim with the original selection. Check size, order and counts again after grading.
2. Identify the first stage that introduced a hitch. Nearest-frame retiming of a draft can repeat or skip frames. Rebuild its map from the original. Before and after grading, check lows in frame differences against neighboring motion. Compensate for camera movement where needed. Review expressions, fingertips and moving background details locally. Preserve deliberate holds. Put only verified redundant absolute source indices in `drop`. Leave it empty when appropriate. Cadence and an engine's skipped-frame count alone cannot establish which frames are redundant.
3. Run [shot_curve.py](../scripts/shot_curve.py) from the skill folder. Each anchor pairs an absolute delivery frame with a retained absolute source frame. Endpoints use the first and last retained frames. The script interpolates linearly between anchors in retained order. Repeat one source index at two anchors for a planned freeze. Pin both sides of a local exclusion, ramp, pause or beat where needed to preserve its duration and phase. For complex approved curves remap their samples directly to the retained index space and apply speed only once. Forward shots only. Split internal hard cuts first.
4. By default the helper writes tables only. Read native graded frames in `keep.csv` order. For trimmed files subtract the original in point. For unretimed graded trims joined in shot order, add `--graded` to select the frames and verify dimensions, counts, order and decoded hashes before saving silent `packed.mp4`. Apply `curve.csv` only to that packed input. Inspect original brackets and fractional position in `trace.csv`. Each fractional sample must stay inside one shot. This describes planned sampling. Review actual frames for occlusion and scene holds.
5. Compare a short section across original, selection, interpolation and upscale. Interpolate at native size and upscale only as needed. Adapt the example style and rate to the source and target. Check local VCut help, model, plan and permissions before adding `--run`. Place the result at 1× and restore captions, transitions and the locked audio. Check real timestamps, audio endpoints, accents, holds and every hard cut. Separately report native selection count, exclusions, interpolation input count, output frames and scope of review.

```sh
python3 scripts/shot_curve.py shots.json mapped --graded native-graded.mp4
vcut enhance mapped/packed.mp4 finished.mp4 --engine anime --style 3d --curve mapped/curve.csv --fps 60
```

Automatic packing uses local FFmpeg, ffprobe and libx264. Supply unrotated square-pixel limited-range BT.709 SDR yuv420p at one resolution and constant frame rate. Include each entire trim, even exposures marked for removal. Resolve original identities and order first. Counts alone cannot detect a wrong take. For other formats omit `--graded` and pack losslessly from the keep table. When piping raw video, declare the measured matrix and range on input to avoid unintended color conversions. Resolve any pixel discrepancy before interpolation.
