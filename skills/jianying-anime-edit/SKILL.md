---
name: jianying-anime-edit
description: Edit user-provided footage to a reference or song. Use for anime edits, beat timing, speed ramps, replay, camera moves, match cuts, Jianying revisions, reference grading, interpolation and 4K finishing.
---

# AnimeFlow · Beat editing

Respond in the user’s language. Use this guide in any language. For extra detail in Chinese, consult only the relevant section of `SKILL.zh-CN.md` or the matching .zh-CN.md reference.

## Start with the edit
1. Identify the approved media, master audio, aspect ratio, frame rate, target length, requested stage and current timeline. Preserve previous versions. For advice, stay at the planning stage. Where a project exists, confirm its name, type, ID and timeline. Use VCut for local work and supported editor actions. Check permissions before sending media, spending credits or exporting.
2. Read [editing and review](references/edit.md). Map the reference by frame, separating hard cuts from holds, flashes, camera changes and replay. For a tutorial, isolate the actual demonstration. Keep the structure the user requested while choosing distinct footage. For music alone, mark actual accents and phrases before choosing subjects.
3. Work backward from the pose the viewer should see. For a suspended beat, move quickly into it and ease down to visible micro-motion. Check subject and camera independently. For a moving match cut, carry direction, scale, angle, eye position and action phase across people. Verify screen left and right. Let a small action end early if it cannot carry another beat.
4. For ramps or revisions open [speed examples](references/speed.md). For a one-frame lead or a bounce that feels late, [check the cut, drum and rebound separately](references/speed.md#cut-early-and-rebound-on-the-beat). For effects read the [effect library](references/effects.md) and check `python3 scripts/effect_log.py show` locally. Test retiming alone before adding camera moves and transitions. Use the [tool recipes](references/tools.md) for inventory, reference motion, project checks and refinement.
5. Present a source-color rough cut with its cut list and synchronized audio. Preserve resolution where feasible. Flag any proxy. Skip final grading, interpolation and super-resolution until this version is approved. Keep an original-speed comparison for disputed moments.
6. Return to original shots with the approved frame map. Check source identity, grade if requested, remove only redundant holds, interpolate within shots, then upscale where needed. Reapply framing, effects and editable text. Keep the soundtrack locked and place rendered ramps at normal speed. Verify gestures, frame count, crop, sync, single captions and artifacts with adjacent shots at normal speed.

For revisions, change only the requested range and compare against the previous timeline. Record useful evidence, failure cases and viewer preference separately. Keep private notes out of public examples. Report actual outputs and remaining review items.
