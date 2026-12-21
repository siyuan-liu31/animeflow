# Speed ramps from real edits

These measurements are examples. Choose the visible event first. Keep the soundtrack and approved cut points fixed while comparing curves.

## What should land?

| Intent | First test | If it misses |
| --- | --- | --- |
| Recognize a face | Rush into the turn, then let the gaze settle | Advance the action or ease the push earlier |
| Feel contact | Mark first touch, grip or weight settling | Let peak motion precede contact |
| Follow a chase | Use one glance and trim extra strides | Try a peak below normal speed |
| Watch one gesture across people | Plan one curve across the group | Match phase, direction and velocity at each cut |
| Turn and wave | Release between two accents | Replace an empty second beat with a reaction |

## Cut early and rebound on the beat

For forward and reverse edits with a camera bounce, lock the soundtrack. Mark the cut, the drum onset and the fastest part of the rebound separately. The action may reverse later. If the intent is a footfall, touch or expression on the beat, time that event instead.

| Intent | Where to cut | What to check |
| --- | --- | --- |
| Match a reference | Map each cut by its timestamp. Use the midpoint of a dissolve or the moment the new subject takes over in a wipe | Preserve variations in lead time. Check which movement lands on the beat before shifting any cuts |
| Cut one frame early | State the timebase. Use the reference rate when matching the source, or the output rate when specified | Count back from the drum once. Keep the peak push speed on the hit even when moving the cut |
| No reference and the edit feels late | Compare a cut on the hit with one a frame earlier. Keep the sound, rebound time and amplitude fixed | Play at normal speed. If the outgoing pose gets lost, reduce the lead or adjust the movement within the shot |

**Convert the lead by duration.** One frame at 30 fps lasts about 33.3 ms, or two frames at 60 fps. One output frame at 60 fps lasts about 16.7 ms. For a drum at output frame 300, a one-frame lead at the 30 fps reference rate means cutting at 298 and rebounding at 300. Subtract the lead from each absolute onset time before rounding to the nearest output frame. For variable frame rates, use adjacent timestamps. Keep millisecond offsets even if two events round to the same frame.

**Shape the rebound.** Allow a slight pullback when there is room. Push fastest on the drum, then ease off. Maximum zoom can come later. For a suspended beat, slow both camera and subject while keeping small movements in the eyes or hair. For a harsh stop, smooth the reversal and check for duplicate end frames. Reduce the source range or zoom excursion if the movement feels too broad.

**Verify the export.** Measure the cut lead and rebound error separately. Use frame differences to locate possible cuts, then inspect them. Estimate relative zoom changes between consecutive frames within a shot and assign each change to the later frame. Exclude flashes and occlusion. Compare with the matching frames before the camera move when available. Mark failed tracks as missing. Listen at normal speed and inspect the sequence at half speed in each delivered orientation.

## Inside a shot

One 60 fps edit used five-frame median speeds at the opening, midpoint and end. Frames are zero-based within each shot.

| Gesture | Frames | In / middle / out | Peak and frame |
| --- | ---: | --- | --- |
| Look back | 56 | 0.24× / 2.43× / 1.09× | 3.39× at 26 |
| Look up while sprinting | 63 | 1.05× / 0.44× / 0.70× | 1.38× at 0 |
| Turn and wave | 58 | 0.44× / 0.63× / 4.59× | 8.01× at 56 |
| Open eyes and glance | 28 | 3.20× / 0.36× / 0.27× | 3.99× at 0 |
| Look up and smile | 26 | 4.77× / 1.21× / 1.90× | 5.49× at 0 |

The wave accelerates into a cut. The seaside wave below slows to reveal a smile. Choose the exit with the next shot playing. These windows differ from the beat measurements.

In another 60 fps edit, same-direction running lasted 27 / 25 / 12 / 26 / 26 frames across shots. A series of eye matches lasted 24 / 28 / 14 / 24. Use a short insert for the middle of an action only when viewers can still read it. Convert cumulative cut times individually when changing frame rate.

## Around a drum hit

The following samples use a 60 fps output. Negative offsets precede the hit.

| Action | Source fps | Peak speed | Offset in frames | Median after hit | Low-speed frames |
| --- | ---: | ---: | ---: | ---: | --- |
| Window turn | 120 | 2.66× | −4 | 0.39× | +4 to +15 |
| Seaside turn | 120 | 4.27× | −2 | 0.53× | +7 to +15 |
| Wave in same shot | 120 | 4.02× | −2 | 0.38× | +6 to +15 |
| Fingertips meeting | 60 | 5.09× | −1 | 3.35× | None |
| Glance while running | 60 | 0.96× | 0 | 0.09× | +3 to +14 |
| Lean into a hug | 23.976 | 8.19× | 0 | 0.86× | +5 to +15 |
| Back view to profile | 23.976 | 5.27× | −1 | 1.46× | +13 to +15 |

Divide the change in source time by the change in output time and assign it to the later frame. Search ±8 frames for the peak. Use +8 through +14 for the median. The last column is the longest run at or below a quarter of that peak during +1 through +15. It may continue outside the window. In the window turn the speed peak led by four frames but visible displacement peaked on the beat. Judge both by eye.

## Adapt a curve

1. For a local beat spacing of 500 ms, compare 100 and 200 ms of residual motion. That is 6 and 12 frames at 60 fps or 3 and 6 at 30 fps. Leave room for the next pickup.
2. Stretch 80 ms of useful source motion over 200 ms for a mean 0.4×. If only 40 ms is useful, try 0.2×. Shorten the slow section if drawings repeat. A source held still cannot supply new motion.
3. For a late gesture within a shot, keep the soundtrack and cut fixed and try moving the gesture 50 ms earlier, about three frames at 60 fps. Compare at normal speed. Revert if rushed. For an earlier cut, [calculate the lead separately](#cut-early-and-rebound-on-the-beat).

## Example CSV

This sparse sample maps 66 input frames at 120 fps to 28 output frames at 60 fps. The accent is output frame 10. Save it as `points.csv`.

```csv
output_frame,source_frame
0,1.76
2,7.856605
6,26.98079
10,44.236218
14,52.946481
18,56.473549
22,59.741617
27,63.56
```

Replace the accent and its source pose for new material. Preserve the dense map for exact replay. Interpolation between sparse points changes local speed. Keep output frames increasing. Equal source positions freeze the action. Explicitly authorize reverse segments. Check [tool recipes](tools.md) and [join diagnostics](edit.md).
