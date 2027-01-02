---
name: jianying-anime-edit
description: Route 唯美卡点流, 立体冲击流, 情绪剧情流 and 动态漫画流 by the requested style. Edit user-provided footage to a reference or song. Use for anime edits, beat timing, speed ramps, replay, camera moves, match cuts, Jianying revisions, reference grading, interpolation and 4K finishing.
---

# AnimeFlow · Beat editing

Reply in the user’s language. For Chinese, read only the relevant section of `SKILL.zh-CN.md` or its linked guide.

## Choose the editing style first

For an explicit style, read only its linked guide. In Chinese use the Chinese column directly. Record the style and scope in the shot list when used. Keep the selected style across revisions until changed. Combine only explicitly requested styles, scoped to their sections. A genre, character, single effect or negated choice does not switch styles. A beauty edit with one flash stays a beauty edit.

| Requested style | English | 中文 |
| --- | --- | --- |
| 唯美卡点流 | [Beauty and beats](references/beauty.md) | [唯美卡点流](references/beauty.zh-CN.md) |
| 立体冲击流 (also 特效冲击流) | [Layered impact](references/impact.md) | [立体冲击流](references/impact.zh-CN.md) |
| 情绪剧情流 | [Emotional narrative](references/story.md) | [情绪剧情流](references/story.zh-CN.md) |
| 动态漫画流 | [Motion manga](references/manga.md) | [动态漫画流](references/manga.zh-CN.md) |

Once selected, skip generic style discovery, unrelated examples and full effect catalogs. Supplement only with current project instructions and records, required tool details and review steps. Keep explicitly styled edits here even with music, narrative or panels. For file lookup, opening projects or discussing labels, skip production guides. Otherwise reuse the current project's explicit choice. For new edits ask once only if the choice matters and has not been delegated.

## Optional native Jianying editing on Windows

When the user explicitly requires editable native speed ramps or effects in JianyingPro on Windows, use the optional [native Windows workflow](references/native-windows.md) instead of pre-rendering those effects. Preserve the selected style and original editor; keep source finishing and editable retiming separate.

## Start with the edit
1. Identify the approved media, master audio, aspect ratio, frame rate, target length, requested stage and current timeline. Preserve previous versions. For advice, stay at the planning stage. Where a project exists, confirm its name, type, ID and timeline. For a new edit, use `vcut editor` and `vcut help timeline` when available. Keep revisions in the original editor. Prefer CLI and load only the selected command. Check permissions before sending media, spending credits or exporting.
2. For unclassified edits read [editing and review](references/edit.md). Map the reference by frame, separating hard cuts from holds, flashes, camera changes and replay. For a tutorial, isolate the actual demonstration. Keep the structure the user requested while choosing distinct footage. For music alone, mark actual accents and phrases before choosing subjects.
3. Work backward from the pose the viewer should see. For a suspended beat, move quickly into it and ease down to visible micro-motion. Check subject and camera independently. For a moving match cut, carry direction, scale, angle, eye position and action phase across people. Verify screen left and right. Let a small action end early if it cannot carry another beat.
4. For unclassified ramps or revisions open [speed examples](references/speed.md). For unclassified one-frame leads or late bounces, [check the cut, drum and rebound separately](references/speed.md#cut-early-and-rebound-on-the-beat). For unclassified effects read the [effect library](references/effects.md) and check `python3 scripts/effect_log.py show` locally. Test retiming alone before adding camera moves and transitions. Use the [tool recipes](references/tools.md) for inventory, reference motion, project checks and refinement.
5. Present a source-color rough cut with its cut list and synchronized audio. Preserve resolution where feasible. Flag any proxy. Skip final grading, interpolation and super-resolution until this version is approved. Keep an original-speed comparison for disputed moments.
6. Return to original shots with the approved frame map. Check source identity, grade if requested, remove only redundant holds, interpolate within shots, then upscale where needed. Reapply framing, effects and editable text. Keep the soundtrack locked and place rendered ramps at normal speed. Verify gestures, frame count, crop, sync, single captions and artifacts with adjacent shots at normal speed.

For revisions, change only the requested range and compare against the previous timeline. Record useful evidence, failure cases and viewer preference separately. Keep private notes out of public examples. Report actual outputs and remaining review items.
