<p align="center">
  <img src="docs/brand/animeflow.svg" width="184" height="184" alt="AnimeFlow filmstrip A with a four-pointed star">
</p>

<h1 align="center">AnimeFlow</h1>

<p align="center">
  <a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a>
</p>

**Turn your footage into an anime edit, a music video or a narrated story.** Five independent Codex skills help you pick shots, plan the timing, check the result and schedule finished work on Douyin. Start with the song, a reference clip, a script or an announcement.

**[Download v0.9.0 · five skills](https://github.com/siyuan-liu31/animeflow/releases/download/v0.9.0/animeflow-0.9.0-skills.zip)** · [Install](#installation) · [Try an edit](#examples) · [Timing reference](skills/jianying-anime-edit/references/speed.md) · [Release and checksum](https://github.com/siyuan-liu31/animeflow/releases/tag/v0.9.0)

**New in v0.9.0** · [Pin a gesture to a beat](skills/anime-mv/references/markers.md#native-frame-selection-and-interpolation) while removing redundant frames. [Render transparent titles and timed lyrics](skills/anime-mv/references/finishing.md) over the approved master.

![Three silent excerpts from a finished edit, playing side by side](docs/showcase/showcase.webp)

## Pick a starting point

| Skill | Try asking |
| --- | --- |
| [`$jianying-anime-edit`](skills/jianying-anime-edit/SKILL.md) | Make the turn rush into the drum hit, then linger on the eyes. Continue the movement across two characters. |
| [`$anime-mv`](skills/anime-mv/SKILL.md) | Put the first reach on the pickup and the hand contact on the stressed syllable. Keep the full audio tail. |
| [`$anime-recap`](skills/anime-recap/SKILL.md) | Explain the choice using only the first three episodes. Leave room for the original dialogue. |
| [`$anime-news-daily`](skills/anime-news-daily/SKILL.md) | Check release dates against official sources. Give me a brief with links and a trailer shot list. |
| [`$douyin-publish`](skills/douyin-publish/SKILL.md) | Prepare two covers, five hashtags and timed chapters. Check existing bookings and show me the plan before uploading. |

## Choose an editing style

Ask `$jianying-anime-edit` for [beauty and beats](skills/jianying-anime-edit/references/beauty.md), [layered impact](skills/jianying-anime-edit/references/impact.md), [emotional narrative](skills/jianying-anime-edit/references/story.md) or [motion manga](skills/jianying-anime-edit/references/manga.md). The skill follows the selected guide through revisions. For a hit, pin the contact pose to a beat, then check the camera recoil separately.

## Reference edit example

In a window-side turn, playback speed peaked **four frames before** the drum hit. The head moved farthest **on** the beat. In a hug, both peaks coincided. Use these [seven measured gestures and a sample CSV](skills/jianying-anime-edit/references/speed.md) to choose a curve for your own footage.

[Editing guide](skills/jianying-anime-edit/references/edit.md) · [Effects by intent](skills/jianying-anime-edit/references/effects.md) · [Tool recipes](skills/jianying-anime-edit/references/tools.md) · [Source, 2× and 4K comparison](https://github.com/siyuan-liu31/vcut-studio/tree/v0.7.1/docs/benchmarks/anime-4k)

## Review workflow

1. **Review the ungraded cut.** Check expressions, action, sound and timing before approval.
2. **Finish the selected shots.** Return to the originals, grade once, then use RIFE 4.26 at source resolution and AnimeVideo V3 for 4K as needed.
3. **Check the result.** Restore subtitles and effects. Compare motion, cuts and audio sync with the approved edit.

## Installation

**Douyin publishing** is included in the ZIP. Copy `skills/douyin-publish` into your project’s `.agents/skills/` directory and start a new session. Planning works offline. Uploads require computer use and a signed-in Douyin Creator Center.

Install only the skills you need. Each skill includes English instructions and detailed Chinese guides. Ask in your preferred language. Keep one installed copy per skill. Shot planning works without models. Install Jianying separately for editor workflows.

### Install with GitHub CLI

Run this inside the target project's Git repository. Your GitHub CLI must support `gh skill`.

This installs all skills available in the repository source. For one skill, replace `--all` with its name, such as `anime-news-daily`. Try it in a separate Git project if you already have a customized skill with the same name.

```sh
gh skill install siyuan-liu31/animeflow --all --agent codex --scope project
```

To use the skill across projects, change `--scope project` to `--scope user`. If you installed it with GitHub CLI, run `gh skill update jianying-anime-edit` to update it. For installs pinned to an older release, use `gh skill update jianying-anime-edit --unpin` to resume tracking releases. To pin this version, append `--pin v0.9.0`.

### Install manually

1. [Download the skills ZIP](https://github.com/siyuan-liu31/animeflow/releases/download/v0.9.0/animeflow-0.9.0-skills.zip) · [SHA256SUMS](https://github.com/siyuan-liu31/animeflow/releases/download/v0.9.0/SHA256SUMS)
2. Copy the entire skill folder from the ZIP or repository source into your project's `.agents/skills/` directory. Use `skills/anime-news-daily` for daily anime news. Keep the scripts and reference files together.
3. Check that `.agents/skills/jianying-anime-edit/SKILL.md` exists, then start a new Codex session in that project.

## Local color styles

Install the editing skill, [VCut Studio v0.9.0](https://github.com/siyuan-liu31/vcut-studio/releases/tag/v0.9.0) and FFmpeg separately. Put vcut on PATH. Replace ref.mp4 with your reference and shot.mp4 with clean footage. Color matching works without models.

```sh
vcut version
vcut deps color
vcut color style save Night --reference ref.mp4 --run
vcut color style list
vcut color preview shot.mp4 --style Night --output review.html --run
```

Open review.html, compare strengths and save the approved JSON. The library starts empty. Run `vcut color style default Night --run` to use Night for subsequent grading commands without an explicit source. Use the approved JSON with `--grade` during refinement.

[Setup and importing styles](https://github.com/siyuan-liu31/vcut-studio/blob/v0.9.0/docs/color.en.md#local-styles) · [Optional CLIP and YOLOX models](https://github.com/siyuan-liu31/vcut-studio/blob/v0.9.0/docs/color.en.md#optional-vision-models)

## Optional local 4K refinement

[VCut Studio v0.9.0](https://github.com/siyuan-liu31/vcut-studio/releases/tag/v0.9.0) · [Model setup](https://github.com/siyuan-liu31/vcut-studio/blob/v0.9.0/docs/anime.en.md) · [Step-by-step commands](skills/jianying-anime-edit/references/tools.md#native-frames-and-finishing)

Add VCut to PATH. Check existing models first. The ZIP includes the skills only. The last line previews a silent 3D shot. Append `--run` after review. Audio inputs require explicit `--mute`. Preserve the original audio for editing.

```sh
vcut version
vcut deps anime
vcut enhance input.mp4 output.mp4 --engine anime --style 3d
```

Use `--style 2d` for 100% model output. 3D and unspecified styles default to 70% model output and 30% conventional resizing. For speed ramps, preview with `interpolate --draft` and reuse the approved mapping on matching native frames with `enhance`. Pass `--engine anime` to both commands. Check `vcut help interpolate` for `--curve`. You can reuse the preview CSV to render the same source at 4K. Place the rendered shot at 1× speed.

> $jianying-anime-edit After approval, refine the selected shots to 4K. Keep the original timing, audio and grade. Show me the comparison and render times.

## Examples

Replace the folder and file names with your own. Start with a short test edit.

> Use $jianying-anime-edit to analyze my reference video. Pick different characters from the Footage folder and cut the first 8 seconds. Keep the mix of short and long shots. Match eyelines and running direction across cuts. Keep the original colors. Show me a rough cut without subtitles and a list of cut points, then wait for my approval.

To revise part of an existing edit, specify what you want to keep from each version.

> Use $jianying-anime-edit to compare versions 2 and 3. Keep the camera movement from version 2 and the smoother turn from version 3. Only change seconds 12–16. Preserve the earlier versions and check that later cuts still land on the beat.

## Tools and requirements

| Task | Tool and scope |
| --- | --- |
| Analyze shots, speed ramps, and transitions | The [skill instructions](skills/jianying-anime-edit/SKILL.md) guide Codex through the footage and cut points. Analysis and export depend on the media tools available on your machine. |
| Find footage | [inventory.py](skills/jianying-anime-edit/scripts/inventory.py) reads folders or CSV, TSV, JSON, and JSONL inventories with custom column mappings. It searches paths and existing tags. Check the footage to confirm characters and actions. |
| Validate the timeline | [timeline.py](skills/jianying-anime-edit/scripts/timeline.py) turns approved frame numbers into a cut list. It can check compatible Jianying draft ZIPs and constant-frame-rate videos. |
| Map source frames to a cut | [shot_curve.py](skills/anime-mv/scripts/shot_curve.py) exports frame tables and a VCut curve. Optional lossless packing uses FFmpeg with libx264 and ffprobe. |
| Add title and lyric layers | [mv_text.py](skills/anime-mv/scripts/mv_text.py) renders transparent MOV files with Pillow, a suitable font, FFmpeg and ffprobe. |
| Create a Jianying draft | Use VCut for Jianying projects by default. This repository includes no editor, rendering engine, or footage library. |

The scripts use Python 3.10+. Native-frame checks need FFmpeg and ffprobe. Motion transfer requires VCut v0.7.1 or later and its anime Python environment.
Keep `shared/` and `skills/` together in a full checkout for the optional repository-level caption checks. The offline tests use synthetic fixtures.

## Tests and feedback

Run the following from the repository root. Tests cover custom columns, duplicate filenames, missing files, fractional frame rates, cut drift, and missing draft assets.

```sh
python3 -m unittest discover -s tests -v
```

[Open an issue](https://github.com/siyuan-liu31/animeflow/issues) with the frame rate, time range, expected result, and what happened. Use made-up filenames and a minimal example. Keep private footage, directory listings, account details, and complete drafts out of public reports.

## License

The code and skill use the [MIT License](LICENSE). The silent preview is licensed for noncommercial display only and is excluded from the MIT License. Use footage you have permission to edit.
