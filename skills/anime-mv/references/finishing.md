# Titles, lyrics and fades

## Pick the right master

Inventory the approved repairs, text, mix and ending. For new text, fades or a stable local patch, start with the approved master at delivery size and rate. Retain prior fixes. Skip repeat grading, frame selection, interpolation and upscaling. For a new take, motion phase or frame rate, return to [native selection](markers.md#native-frame-selection-and-interpolation) and re-align repairs. When changing only the ending, recover just the corresponding clean range. If text is already burned in, check the project for a clean version.

## Follow the vocal

- Check title, credit, punctuation and unusual initial characters against the supplied spelling. For a vocal at time zero and a first-second credit, overlay the opening shot in negative space. Show the first lyric on time. Extend and retime the piece only if requested. At 60 fps the first second spans frames 0–59. Check the first title-free frame at the actual rate.
- Listen to isolated phrases to catch clipped pickups, breaths, repeats and sustained vowels. Preserve the supplied words. Compare the concatenated lyrics ignoring whitespace after reflow, including repetitions. Break at natural phrases. Save an editable SRT. Record phrase color changes separately. Claim syllable sync only after checking each syllable.
- Preview the opening, brightest and darkest scenes, longest line and gesture close-ups. Check glyph coverage, contrast and cropping at phone size. Keep faces, hands and app controls clear. For snowy nights try a warm calligraphic title, a fine snow crystal and a soft dark edge around moon-white lyrics that sweep to pale gold. Make short credits readable immediately.

## Optional transparent strips

[mv_text.py](../scripts/mv_text.py) renders silent transparent MOV layers independently. Use local Pillow, FFmpeg, ffprobe and fonts covering the text. Run from the skill folder. Adapt the filenames, credits, duration, frame count and frame rate to the project. Render only requested layers into new paths.

```sh
python3 scripts/mv_text.py title.mov --title "Song" --credit "By  Artist" --title-font brush.ttf --font text.ttf --fps 60 --seconds 1
python3 scripts/mv_text.py lyrics.mov --srt lyrics.srt --font text.ttf --fps 60 --frames 3600
```

Designed for single-line lyrics in landscape video. Supply sequential SRT cues from 1, one plain line each, without overlap. Fractional rates such as 30000/1001 work. Optionally pass `--pins pins.json`. For example `{"2":3150}` puts the sweep at the first ASCII space of cue 2 at 3150 ms from song start. Use an instant inside the cue. Other lines use a smooth phrase sweep. Re-segment long lines against the vocal.

For 3840×2160 try the 1720×640 title strip in open space on the left and the 1800×256 lyric strip at top-left coordinates (1020,1790). Scale for other sizes. Recompose for portrait. Composite straight alpha. With FFmpeg overlay use `eof_action=pass:repeatlast=0` on the short title layer so it clears without truncating the video. Map the approved audio independently.

## Distinguish the requested fades

| Direction | Treatment |
| --- | --- |
| Character disappears first | Follow [character removal](generated-story.md#decide-from-the-returned-footage) for body, shadows and uncovered set. Check whether an empty hold is wanted. |
| Picture gradually darkens | Fade the whole scene to black with the character present. Recover the clean shot first if an earlier version removed the person separately. Fade the last lyric earlier or include it in the final fade. |
| Volume decreases | Place the fade on the final mix around the last sustained syllable. Keep the last word intelligible. For synchronized fades use a common interval rounded to video frames and audio samples independently. Preserve audio on visual-only edits. |

For example, take a final shot starting at frame 4810 at 60 fps with 107 frames to black. After text compositing use `fade=t=out:s=4810:n=107` and for audio `afade=t=out:st=80.166667:d=1.783333:curve=hsin` on a common zero-based timeline. Recalculate from actual frame count, track length and intended black hold. Audio fades require audio encoding.

Review the first frame, title exit and next frame, midpoint of each cue, quick changes, repaired gestures and tail on the exported file. Verify stream starts, durations, frame count and timestamps. Sample brightness and audio attenuation relative to the same windows on the master. Motion and lighting affect instantaneous values. Listen for an abrupt cutoff. Inspect final black, silence and residual text. Supply the master, editable lyrics and opening/ending preview as useful. Specify burned-in text and any audio changes.
