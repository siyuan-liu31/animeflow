# AnimeFlow · Anime edits, recaps and music videos

[简体中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

Choose the main timeline. Each skill works independently.

- [`$jianying-anime-edit`](skills/jianying-anime-edit/SKILL.md) matches reference cuts and motion.
- [`$anime-recap`](skills/anime-recap/SKILL.md) maps narration and dialogue to scenes, from trailers to multi-season recaps.
- [`$anime-news-daily`](skills/anime-news-daily/SKILL.md) checks official anime announcements and prepares a daily script, captions, and a video handoff.
- [`$anime-mv`](skills/anime-mv/SKILL.md) syncs footage and lyric cues to an existing recording.

**[Download AnimeFlow v0.5.0 · All four skills](https://github.com/siyuan-liu31/animeflow/releases/download/v0.5.0/animeflow-0.5.0-skills.zip)** · [Release notes and checksum](https://github.com/siyuan-liu31/animeflow/releases/tag/v0.5.0)

**New in v0.4.0 · [Save and reuse a local color style](#local-color-styles)**

Extract the ZIP and copy the complete folders you want from `skills/` into your project’s `.agents/skills/`. Back up local edits before updating. Start a new Codex session.

Keep `shared/` and `skills/` together for [timeline and caption checks](docs/llm-wiki.md). Extracting embedded text subtitles requires `ffmpeg`.

## Reference edit example

**Cut your own footage to the rhythm of a reference video.** Codex identifies cuts, matches shots by movement, and gives you a rough cut with filters and color grading so you can judge the look and timing together.

[Install](#installation) · [Try an 8-second edit](#examples) · [Review workflow](#review-workflow) · [Tool options in Chinese](skills/jianying-anime-edit/references/tools.md) · [Changelog in Chinese](CHANGELOG.md)

![Three excerpts from the finished edit playing side by side without sound](docs/showcase/showcase.webp)

*Three excerpts from the finished edit 《心动定格》, shown side by side without audio.*

[Compare the same shot at source resolution, 2× and 4K. The report includes slow motion, occlusion artifacts and 18 timings.](https://github.com/siyuan-liu31/vcut-studio/tree/v0.6.0/docs/benchmarks/anime-4k)

## Review workflow

1. **Review the rough cut.** Check the characters, shot order, sound, cuts on the beat, speed ramps, filters, and color grade. If you request changes, you get a revised rough cut before processing begins.
2. **Refine approved shots.** Return to the selected source clips before grading, titles and effects. When needed, interpolate at source resolution with RIFE 4.26, select frames along the approved speed curve, then upscale to 4K with AnimeVideo V3.
3. **Check the final edit.** Codex puts the processed shots back on the timeline, reapplies the approved look, and adds subtitles and effects. It compares the action, cut points, and audio sync against the approved version.

## Installation

Install only the skills you need. The instructions are in Chinese. Shot planning works without models. Install Jianying separately for editor workflows.

### Install with GitHub CLI

Run this inside the target project's Git repository. Your GitHub CLI must support `gh skill`.

This installs all skills available in the repository source. For one skill, replace `--all` with its name, such as `anime-news-daily`. Try it in a separate Git project if you already have a customized skill with the same name.

```sh
gh skill install siyuan-liu31/animeflow --all --agent codex --scope project
```

To use the skill across projects, change `--scope project` to `--scope user`. If you installed it with GitHub CLI, run `gh skill update jianying-anime-edit` to update it. For installs pinned to an older release, use `gh skill update jianying-anime-edit --unpin` to resume tracking releases. To pin this version, append `--pin v0.5.0`.

### Install manually

1. [Download the skills ZIP](https://github.com/siyuan-liu31/animeflow/releases/download/v0.5.0/animeflow-0.5.0-skills.zip) · [SHA256SUMS](https://github.com/siyuan-liu31/animeflow/releases/download/v0.5.0/SHA256SUMS)
2. Copy the entire skill folder from the ZIP or repository source into your project's `.agents/skills/` directory. Use `skills/anime-news-daily` for daily anime news. Keep the scripts and reference files together.
3. Check that `.agents/skills/jianying-anime-edit/SKILL.md` exists, then start a new Codex session in that project.

## Local color styles

Install the editing skill, [VCut Studio v0.6.0](https://github.com/siyuan-liu31/vcut-studio/releases/tag/v0.6.0) and FFmpeg separately. Put vcut on PATH. Replace ref.mp4 with your reference and shot.mp4 with clean footage. Color matching works without models.

```sh
vcut version
vcut deps color
vcut color style save Night --reference ref.mp4 --run
vcut color style list
vcut color preview shot.mp4 --style Night --output review.html --run
```

Open review.html, compare strengths and save the approved JSON. The library starts empty. Run `vcut color style default Night --run` to use Night for subsequent grading commands without an explicit source. Use the approved JSON with `--grade` during refinement.

[Setup and importing styles](https://github.com/siyuan-liu31/vcut-studio/blob/v0.6.0/docs/color.md#本机调色风格库) · [Optional CLIP and YOLOX models](https://github.com/siyuan-liu31/vcut-studio/blob/v0.6.0/docs/color.md#安装可选模型)

## Optional local 4K refinement

[VCut Studio v0.6.0](https://github.com/siyuan-liu31/vcut-studio/releases/tag/v0.6.0) · [Model setup](https://github.com/siyuan-liu31/vcut-studio/blob/v0.6.0/docs/anime.md) · [Step-by-step commands](skills/jianying-anime-edit/references/tools.md#用-vcut-精修到-4k)

Add VCut to PATH. Check existing models first. The ZIP includes the skills only. The last line previews a silent 3D shot. Append `--run` after review. Audio inputs require explicit `--mute`. Preserve the original audio for editing.

```sh
vcut version
vcut deps anime
vcut enhance input.mp4 output.mp4 --engine anime --style 3d
```

Use `--style 2d` for 100% model output. 3D and unspecified styles default to 70% model output and 30% conventional resizing. For speed ramps, use `interpolate`, select frames in your editor, then run `upscale`. Pass `--engine anime` to both commands. With VCut v0.6.0, check `vcut help interpolate` for `--curve`. You can reuse the preview CSV to render the same source at 4K. Place the rendered shot at 1× speed.

> $jianying-anime-edit After approval, refine the selected shots to 4K. Keep the original timing, audio and grade. Show me the comparison and render times.

## Examples

Replace the folder and file names with your own. Start with a short test edit.

> Use $jianying-anime-edit to analyze my reference video. Pick different characters from the Footage folder and cut the first 8 seconds. Keep the mix of short and long shots. Match eyelines and running direction across cuts. Apply filters and color grading. Show me a rough cut without subtitles and a list of cut points, then wait for my approval.

To revise part of an existing edit, specify what you want to keep from each version.

> Use $jianying-anime-edit to compare versions 2 and 3. Keep the camera movement from version 2 and the smoother turn from version 3. Only change seconds 12–16. Preserve the earlier versions and check that later cuts still land on the beat.

## Tools and requirements

| Task | Tool and scope |
| --- | --- |
| Analyze shots, speed ramps, and transitions | The [skill instructions](skills/jianying-anime-edit/SKILL.md) guide Codex through the footage and cut points. Analysis and export depend on the media tools available on your machine. |
| Find footage | [inventory.py](skills/jianying-anime-edit/scripts/inventory.py) reads folders or CSV, TSV, JSON, and JSONL inventories with custom column mappings. It searches paths and existing tags. Check the footage to confirm characters and actions. |
| Validate the timeline | [timeline.py](skills/jianying-anime-edit/scripts/timeline.py) turns approved frame numbers into a cut list. It can check compatible Jianying draft ZIPs and constant-frame-rate videos. |
| Create a Jianying draft | Use VCut for Jianying projects by default. This repository includes no editor, rendering engine, or footage library. |

Both scripts use the Python 3.10+ standard library. Media probing and output timestamp checks also require `ffprobe`. The offline tests need no footage.

## Tests and feedback

Run the following from the repository root. Tests cover custom columns, duplicate filenames, missing files, fractional frame rates, cut drift, and missing draft assets.

```sh
python3 -m unittest discover -s tests -v
```

[Open an issue](https://github.com/siyuan-liu31/animeflow/issues) with the frame rate, time range, expected result, and what happened. Use made-up filenames and a minimal example. Keep private footage, directory listings, account details, and complete drafts out of public reports.

## License

The code and skill use the [MIT License](LICENSE). The silent preview is licensed for noncommercial display only and is excluded from the MIT License. Use footage you have permission to edit.
