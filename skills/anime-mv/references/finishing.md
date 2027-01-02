# Titles, lyrics and fades

For new work, preview `vcut timeline export` and use `--run` to create a file. Jianying takes .otioz with full source media, CapCut takes .stdraft.json, local previews use .mp4. Preserve existing project IDs and versions. Jianying commands apply only to Jianying.

## Pick the right master

Inventory the approved repairs, text, mix and ending. For new text, fades or a stable local patch, start with the approved master at delivery size and rate. Retain prior fixes. Skip repeat grading, frame selection, interpolation and upscaling. For a new take, motion phase or frame rate, return to [native selection](markers.md#native-frame-selection-and-interpolation) and re-align repairs. When changing only the ending, recover just the corresponding clean range. If text is already burned in, check the project for a clean version.

## Follow the vocal

- Include only the requested title, credits and lyrics. Verify spelling and punctuation. Overlaying text retains the timeline and vocal onset. A separate lead-in shifts sync by its added duration. Check the first and last title frames and readable time at delivery rate.
- Listen to isolated phrases to catch clipped pickups, breaths, repeats and sustained vowels. Preserve the supplied words. Compare the concatenated lyrics ignoring whitespace after reflow, including repetitions. Break at natural phrases. Keep editable lyrics, for example in an SRT. Record phrase color changes separately when used. Claim syllable sync only after checking each syllable.
- Preview the opening, brightest and darkest scenes, longest line and gesture close-ups. Check glyph coverage, contrast and cropping at phone size. Keep faces, hands and app controls clear. Choose typography, color and movement for the composition and the project. Make short credits readable immediately.

## Optional transparent strips

[mv_text.py](../scripts/mv_text.py) renders silent transparent MOV layers independently. Use local Pillow, FFmpeg, ffprobe and fonts covering the text. Run from the skill folder. Adapt the filenames, credits, duration, frame count and frame rate to the project. Render only requested layers into new paths. Set FPS, TITLE_SECONDS and TOTAL_FRAMES to the delivery rate, title duration and total video frame count.

```sh
python3 scripts/mv_text.py title.mov --title "Song" --credit "By  Artist" --font text.ttf --fps "$FPS" --seconds "$TITLE_SECONDS"
python3 scripts/mv_text.py lyrics.mov --srt lyrics.srt --font text.ttf --fps "$FPS" --frames "$TOTAL_FRAMES"
```

These single-line landscape strips use white text with a dark edge by default, without ornaments or color sweep. Pass `--style snow` on the desired layer for a decorative snow title or star accents with a gold lyric sweep. Fit the 1720×640 title and 1800×256 lyric strips to the composition. Recompose portrait or multi-line layouts separately.

Supply sequential SRT cues from 1, one plain line each, without overlap. Fractional rates such as 30000/1001 work. Adding `--pins pins.json` enables a sweep across all lyrics, including with undecorated text. Unmarked lines follow their cue durations. For example `{"2":3150}` puts the sweep at the first ASCII space of cue 2 at 3150 ms from song start. Use an instant inside the cue.

Composite straight alpha. With FFmpeg overlay use `eof_action=pass:repeatlast=0` on the short title layer so it clears without truncating the video. Map the approved audio independently.

## Distinguish the requested fades

| Direction | Treatment |
| --- | --- |
| Subject disappears separately | Reconstruct the hidden background, reflections, shadows and occlusion. Check partial opacity for double edges and gaps. |
| Picture gradually darkens | Fade the whole composition to the target color. Keep approved local effects unless the change replaces them. In that case recover just the clean interval. Time text exits to the design. |
| Volume decreases | Set the interval on the intended track or mix. Keep essential audio intelligible and listen for an abrupt cutoff. |

Choose the effects independently. Preserve audio for picture-only changes. For synchronized fades, use the same time origin and round the interval to frames and samples separately. FFmpeg provides `fade` and `afade`. Processing the audio requires re-encoding it.

Review relevant endpoints, cue changes, repaired actions and joins. Verify stream origins, duration, frame count and timestamps. For requested fades sample brightness or compare levels with matching windows of the original mix and play the result. Test for final black or silence only when requested. Report relevant changes to audio, burned-in text and gaps in verification.
