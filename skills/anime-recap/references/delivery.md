# Captions and delivery

For new work, preview `vcut timeline export` and use `--run` to create a file. Jianying takes .otioz with full source media, CapCut takes .stdraft.json, local previews use .mp4. Preserve existing project IDs and versions. Jianying commands apply only to Jianying.

Lock the recorded voice first. Maintain a row per line with timeline time, episode, source in/out, speaker, required dialogue, subtitle file and picture. Confirm language and edition. Extract embedded text streams where permitted. Image subtitles need separate transcription and review. Preserve entrances, music and dialogue tails.

## Constant-speed example

Save the following as `map.json` next to a matching UTF-8 `source.srt`. All times are milliseconds. Keep a cue covering the interval from 501 to 1501 ms to test this example.

```json
[{"source":"source.srt","source_start_ms":501,"source_end_ms":2501,"timeline_start_ms":600,"timeline_end_ms":1600}]
```

From this skill folder run [retime_subtitles.py](../scripts/retime_subtitles.py).

```sh
python3 scripts/retime_subtitles.py map.json dialogue-v2.srt --require-cues
```

The visible portion maps to 600–1100 ms. Clip a cue to the source selection before scaling. Missing cues need investigation. For speed ramps, split into verified segments or use the actual time map and check each line by ear. Preserve silence and review text spanning cuts.

## Editor handoff

- Confirm the project name, type, ID and active timeline. Duplicate the approved timeline in the same project. Preserve editable tracks, fonts, previous exports and media references. Check outstanding tasks before retrying.
- `vcut captions presets` lists local presets where supported. Apply a supported preset to a copy with `vcut captions apply --preset "Bottom" --track 1 --input copy.json --output styled.json` after substituting a real preset and track. Compare the result against the original. Test the longest title, outlines and descenders at delivery resolution. Keep upper titles independent.
- Check draft and final file for repeated dialogue, missing captions, embedded tracks and player-generated duplicates. Review dialogue handoffs with sound. From the full repository run `python3 shared/check_delivery.py plan.json dialogue-v2.srt --required required.srt` with the actual constant-rate plan and approved cue list. Recheck first and last words after trims.
- Use the authorized export settings. Inspect duration, frame rate, dimensions, audio channels, bitrate, opening and last frame. Review a repaired section with both neighboring shots and verify unchanged timing elsewhere. Report exact artifacts, remaining uncertainties and any missing dependencies.
