# Optional Windows adapter for native Jianying drafts

Use this optional route when the user explicitly asks for editable native speeds/effects in JianyingPro on Windows, rather than pre-rendered camera or speed effects. It complements, rather than replaces, VCut's editor workflows and the existing style, effect, motion and impact guides. It requires an independently installed MediaCLI `jy` and JianyingPro. No model or media is included.

## Resources and local paths

`scripts/native_jy.py` routes to the installed `jy_cli`. By default it discovers MediaCLI under the current user's local application-data directory; use `ANIMEFLOW_MEDIACLI` for a different installation, `JY_JIANYING_CACHE` or `JY_DRAFT_ROOT` for a different cache or drafts folder. On Windows, a native local drive path must be probed locally (not mistaken for a remote PC path). The adapter scopes changes to its current process. New draft compilation uses existing media references, does not stage or register, and rejects overwriting existing drafts. Do not modify an open or encrypted project.

```powershell
python scripts/native_jy.py resolve text_animation "渐显"
python scripts/native_jy.py resolve transition "叠化" --online
```

The optional online lookup combines exact catalogue identity with a unique on-disk package path; `ready` does not imply successful native playback or export. It does not download. Only use live lookups, fetch permitted materials or send media within the task's authorization. Do not fabricate resource IDs/paths or assume VIP entitlement. Consult the installed CLI help and USAGE for actual schema fields; existing effect and impact guides remain authoritative for artistic decisions.

## Separate source and destination times

For a project intentionally configured at 60 fps, `scripts/speed_planner.py` solves positive forward speed curves from a selected source interval and an independent target duration, preserving cumulative cut positions on the 60 fps frame grid. Keep source media at the requested frame rate (e.g. 120 fps when requested); do not reduce source cadence just because a draft uses 60 fps. The existing default source/target frame rates of other workflows are unchanged.

Input is a new draft specification. The clip's `duration` is the target duration (seconds), `source_start` the source in-point, and `speed_plan.source_duration` the source duration in seconds. A `speed_plan` can use `fast-slow`, `slow-fast`, `fast-slow-fast`, `linear`, or positive custom `points` from position 0 to 1. For example:

```json
{"canvas":{"width":1920,"height":1080,"fps":60},"clips":[{"path":"shot.mp4","source_start":0.1,"duration":0.8,"speed_plan":{"source_duration":0.5,"preset":"fast-slow"}}]}
```

```powershell
python scripts/speed_planner.py prepare --spec plan-input.json --out-spec compiled-spec.json --plan speed-plan.json --curve-basis target
python scripts/native_jy.py draft build --spec compiled-spec.json --speed-plan speed-plan.json -o new-draft
python scripts/speed_planner.py verify --draft new-draft --plan speed-plan.json
```

Keep the input, compiler spec and report in one directory. Outputs must be new. The report binds its spec with SHA-256, records target frame boundaries, source/target ranges, quantized points and predicted source offsets; it rejects out-of-range anchors rather than inventing precise gesture timing. The compiler verifies actual source media length and writes separate native source and target timeranges and a referenced curve material. A non-unit speed or curve lacking a plan is rejected by this optional adapter. Existing projects, other editors, freeze and reverse edits continue through their existing workflows.

**Calibration boundary:** piecewise-linear `target` (integral of speed) and `source` (integral of reciprocal speed) are explicit candidate coordinate systems; a successful numeric/JSON check does not establish Jianying's actual curve interpolation convention. Compare a known moving or time-marked short shot in the actual editor/export before selecting a basis for a version; after export separately check cut, gesture and beat. Do not claim untested effects or exact native timing. Native rendering may be unavailable on a particular Windows setup; report the limitation, and only use a pre-rendered fallback when permitted. Keep source-time-domain interpolation/upscaling separate from editable native retiming; never apply the same curve twice.
