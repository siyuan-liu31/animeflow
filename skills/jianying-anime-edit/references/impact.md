# Layered impact edits

Pick the visible event for each major accent. It could be first contact, a ball leaving a boot, eyes opening or fingers crossing a letter. Keep approved sections. For a color-only fix, jump to lettering and review with the original audio and action map locked.

## Reference and source

1. Inspect the actual timestamps, frame rate and offsets. For frame-by-frame work decode and number every frame in the requested range, keeping reference and excerpt indices. Use thumbnails for navigation. Inspect short flashes, contacts and occlusions at full size. Report coverage. Match different rates by elapsed time.
2. Log output frame, time, shot, source pose, onset, cut, point of contact, foreground mask, near and far letter colors, outline, focus, camera direction and rebound peak separately. Distinguish observed motion from proposed techniques. A flash with continuous motion underneath may belong to one shot.
3. Use authorized footage and audio. When changing shows and copy, preserve the reference rhythm and spatial relationships while redesigning wording, line breaks and occlusion for the new silhouette. Seek anticipation, contact, reaction and exit in source handles. Prefer continuous footage for fast action. For held compositions look for clear edges, open space near the eyes and a hand or prop that can cross type.
4. With music alone, listen through first. Preflight `vcut fx plan music.wav --fps 30 --output cues` with the actual rate and track, then add `--run` for local analysis. Compare candidate transients with bass attacks, vocals, effects and echoes by ear. Remove incidental strikes between accents. Carry a single movement through a repeated phrase and let focus or type carry secondary beats.

## Contact timing

Mark the last open gap, first visible touch, deformation and release on unadorned frames. Lock audio and round each absolute onset to the nearest output frame. Cuts may lead, speed may peak before touch and recoil often follows. Move a late flash on its own. Remap the source if the subject is still winding up. Check trim offsets, timestamps and frame rate for drift.

Let the direction read, accelerate into contact and ease into reaction. Try one or two readable frames at 30 fps. Account for existing holds and scale by time. Split discontinuities, never interpolate across a cut. Add anchors or shorten the source span if speed skips an important pose.

Use [impact_curve.py](../scripts/impact_curve.py) for a forward, monotone cubic Hermite map per CFR shot. Count frames in the actual input. Keys pair absolute output frame with local source position, inclusive endpoints, zero based. Subtract source in-points after trimming and remap by original time after deduplication. Hits pair absolute onset seconds with integer contact poses. Example only.

```json
{"fps":30,"source_frames":40,"keys":[[60,0],[63,2],[65,10],[66,15],[67,15],[70,18],[74,27]],"hits":[[2.2,15]]}
```

Run from the skill root with working paths. Inspect preflight before adding `--run` to preview. Keep audio separate.

```sh
python3 scripts/impact_curve.py shot.json hit.csv
vcut interpolate shot.mp4 preview.mp4 --engine anime --style 2d --curve hit.csv --fps 30 --mute --draft
```

Output CSV starts at local zero. Here global F66 is local F6, with two frames of pose 15. Check grid_ms, the frame time minus onset in milliseconds. first_nearest and first_strict bound the first global frame sampling that pose with half-frame ties resolved up or down. If they differ, check the decoded frames. For early contact keep the preceding source position more than half a frame below the pose. A one-million-frame single-shot limit catches accidental microsecond input. Verify the rendered result for duplicate drawings, occlusions and shifts.

## Masks and depth

Use original action intact when no layer crosses it. For wraparound type, selective focus or parallax check installed capabilities. A local ISNet-Anime matte plus small hand masks is one option. Report custom compositing separately from VCut processing.

Cache mattes by source, frame and crop. Reuse a held pose, inspect each distinct moving source frame and remap masks with it. Repair fingers, hair, umbrella edges, blade highlights and balls with tracked polygons or constrained color selection. Remove stray people and reopen gaps. Check light and dark backings and temporal chatter. Align before smoothing.

Stack clean plate, far type and arcs, character, near type and arcs, crossing fingers or props, then sparse particles. Repair the plate or reduce travel if the subject appears twice. Transform local masks with the subject and inspect before, during and after crossings. Pivot around eyes, contact or fingertips. Move near planes faster than distant ones. Rack sharpness from fingers to eyes. Match floor perspective, inspect corners at maximum travel and reduce added shake over native whip moves.

## Lettering

Place rear titles behind the subject and project floor text to a quadrilateral. For an orbit, place glyphs along an ellipse using sine for lateral position and cosine for depth and scale. Draw the far arc first, subject next and near arc last. Narrow edge-on glyphs and soften close passes. Protect eyes, contacts and essential words on small screens.

Time entrance, pause, color, outline, fill and exit per group. Let type pause during subject movement. Briefly invert the main word, light front groups in sequence and let a second line answer later. Restore base colors. Inspect each change independently. Use solid dark strokes over white. Let fingers occlude near letters, a rim interrupt an orbit or a ball pass between text layers.

## Impact and recoil

At 30 fps try accelerating over the preceding three frames with directional blur clearing before contact. On contact preserve the silhouette, center a restrained highlight and push toward the touch point. One frame later try a two-tone silhouette and camera overshoot. During the next few frames restore the drawing, damp the return and emit debris from the hit. Leave room to read the reaction. Vary by footage.

Separate kick from net impact or punch from wall impact. Reuse existing impact drawings. Alternate restrained text changes, lines and clear original poses with stronger accents. Avoid dense full-screen flashes. Let the closing title settle.

## Example sequence

Open quietly on a gaze or raised hand. Establish direction on first contact, stay on axis for the next hit, change angle with the original drawing and answer with a turn. Flight and collision can use separate accents. On a sustained phrase follow the hand to the eyes and pull back to a held pose. Open type behind the figure and clear the foreground as motion resumes. Shorten for fewer actions.

In one revision the hand grip still occupied the kick accent and the source map skipped contact. Compress the approach, pin the missing kick pose and preserve the reaction. Check without flash, then place the two-tone accent a frame later. Keep earlier strikes locked.

## Review and delivery

Review retiming alone, then camera and masks, then full type and sound. Play adjacent shots at speed and step through contacts, color changes and masking. Thin out a chaotic second half by restoring continuous movement.

Keep source maps, curves, type cues and mattes by version. Check frame count, stream starts, unexpected blanks and audio tail. For unchanged music use normalized correlation on distinctive early, middle and late windows. Replace silent or ambiguous windows. Verify visible timing separately. Label synchronized comparisons and deliver only the requested assets.

Review at source resolution with intentional accent colors. After approval finish clean sources, avoiding interpolation across cuts or graphics, then composite and recheck. For Jianying keep versions on separate timelines in the same project, audio independent and rendered ramps at normal speed. Identify editable and baked elements and distinguish file checks from client verification.
