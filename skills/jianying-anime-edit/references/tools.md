# Tool recipes

For new work, preview `vcut timeline export` and use `--run` to create a file. Jianying takes .otioz with full source media, CapCut takes .stdraft.json, local previews use .mp4. Preserve existing project IDs and versions. Jianying commands apply only to Jianying.

Run Python 3.10+ commands from this skill folder. Use fresh output paths. Install FFmpeg and ffprobe for media checks. Install [VCut Studio](https://github.com/siyuan-liu31/vcut-studio) separately for the VCut steps. Local planning does not require an editor account.

## Find shots

```sh
python3 scripts/inventory.py ./Footage --match 'turn|glance' --probe -o candidates.jsonl
python3 scripts/inventory.py library.csv --root ./Footage --map path=location --map subject=actor --map action=gesture -o library.jsonl
```

Inspect candidate frames before assuming the filename describes a gesture. Keep full paths private. Check duplicate filenames and source availability. See [inventory.py](../scripts/inventory.py).

## Transfer motion

```sh
vcut motion analyze reference.mp4 --output analysis.json --run
python3 scripts/motion.py target.mp4 --report analysis.json --shot 1 --camera reference --fps 60 --output plan.json
vcut interpolate target.mp4 preview.mp4 --engine anime --motion plan.json --fps 60 --draft --run
```

Use a silent target or explicit authorized `--mute`. Inspect the reference shot number, frame count, reversals and coverage. Review [motion.py](../scripts/motion.py) output without camera movement first. Replace unsuitable action. Recheck timing and cropping before approval.

## Native frames and finishing

```sh
python3 scripts/check_native.py original.mp4 clean.mkv --start 1.25 --frames 48 --graded graded.mp4
vcut deps color
vcut color style list
vcut color preview shot.mp4 --reference ref.mp4 --output review.html --run
vcut color match shot.mp4 --reference ref.mp4 --output look.json --run
vcut color apply shot.mp4 --grade look.json --output graded.mp4 --run
```

Use [check_native.py](../scripts/check_native.py) with matching actual ranges and optional graded material. Check the native dimensions, rate, frame sequence and crop. The grade example is independent of the native check. Prefer the current reference. Without one use a selected local style or configured default. Create styles only when requested. Grade once after approval.

```sh
vcut deps anime
vcut interpolate shot.mp4 selected.mp4 --engine anime --style 2d --fps 60 --curve points.csv --draft --run
vcut enhance graded.mp4 final.mp4 --engine anime --style 2d --fps 60 --curve selected.mp4.curve.csv --run
```

Use [model setup](https://github.com/siyuan-liu31/vcut-studio/blob/main/docs/anime.en.md) and a [compatible CSV](speed.md). Preview and graded inputs need the same source frame sequence and timestamps. Recreate compact keys if applicable. Use `--bidirectional` for approved reverse CSV motion. Replay camera plans with `--motion`. RIFE runs before UHD upscaling. Use 100% blending for 2D and 70% for 3D unless the user chooses otherwise. Place finished shots at 1×. Keep the approved soundtrack.

## Timeline checks

Use a separate timeline in the same verified project. Do not reimport the media bin unless requested. For [timeline.py](../scripts/timeline.py) save `{"fps":60,"cuts":[0,30,60]}` as `cuts.json` for a one-second test. The last boundary is exclusive.

```sh
python3 scripts/timeline.py cuts.json --table
python3 scripts/timeline.py cuts.json --draft draft.zip --movie export.mp4
```

The second command requires a compatible draft and corresponding constant-rate movie. Inspect transitions and layered effects manually. Check editable text, single captions, audio sync and the first and final frames. Keep user media and complete drafts out of public reports.
