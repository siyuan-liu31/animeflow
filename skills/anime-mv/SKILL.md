---
name: anime-mv
description: Make a narrative music video from an existing recording. Plan and generate original scenes from lyrics and character references, or edit supplied animation, comics or footage. Use for sung lyric timing, title and lyric overlays, fades, continuity and local shot repairs.
---

# AnimeFlow · Music videos

Reply in the user’s language. For Chinese, read only the relevant section of `SKILL.zh-CN.md` or its linked guide.

Choose storytelling, visual treatment and delivery settings from the current brief, recording and assets. Keep one-off directions, parameters and permissions local to their project. In revisions retain approved decisions outside the requested change.

Keep the supplied recording as the master. Verify the exact mix, time origin, duration, frame rate, aspect ratio and requested deliverable. Preserve pauses, pickups, breaths and the tail. For reference-driven editing use jianying-anime-edit. For spoken narration use anime-recap.

When the song needs new story footage, read [Generating narrative shots](references/generated-story.md) before writing prompts or commissioning shots. In a mixed edit apply it only to new or replacement shots. For Chinese instructions use [剧情镜头生成](references/generated-story.zh-CN.md). Separate planning, generation and finishing according to the requested scope.

For an approved MV, route gesture errors to [contact repair](references/continuity.md#contact-defects) and credits, timed lyrics or ending changes to [finishing](references/finishing.md) ([中文版](references/finishing.zh-CN.md)). Preserve approved patches. Skip native reconstruction for same-rate overlays or local fixes.

1. Listen through before cutting. Mark actual vocal entries, stresses, instrumental changes and silence separately. Verify repeated lines against the recording. Keep uncertainties explicit. Ask for missing source material if the requested sync depends on it.
2. Choose a visual arc for each passage. Align important gestures with relevant syllables or musical accents. Allow lead-in and follow-through. A reaction can span a bar. Avoid automatic cuts on every word. Preserve screen direction and signal any changes of perspective or time.
3. Check [continuity](references/continuity.md) at each join. Compare the shot at original speed, with the time map, then with camera movement. Keep readable poses and intentional rests. Inspect single-frame flashes and repeated drawings. Use the supplied assets and authorized tools only.
4. Convert only confirmed picture boundaries with [markers](references/markers.md). Keep the exact lyric timestamps and the master audio independent of the rounded frame plan. Provide a cue sheet, source in/out, visible action and proposed cuts before expensive processing.
5. Review the rough cut at playback speed and get approval before refinement. For native enhancement or a frame-rate revision, follow [native frame selection and interpolation](references/markers.md#native-frame-selection-and-interpolation). Rebuild from original shots, verify redundant exposures locally, pin timing, interpolate inside each shot, then upscale as requested. A previous export may contain sampling repeats. Keep the locked audio separate.
6. For a new edit, use `vcut editor` and `vcut help timeline` when available. Keep revisions in the original editor. Prefer CLI and load only the selected command. When adding lyrics, keep text editable where possible, check font coverage, line breaks and safe margins, and avoid a second caption layer. Verify the final file against the master from opening pickup to last audible decay. For fixes preserve surrounding cuts, previous versions and approved audio. State whether you delivered a plan, a draft or a verified export.
