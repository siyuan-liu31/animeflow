# Effects by visual intent

Start with the [beat and pose](edit.md). Listen once with no picture. Mark phrases and changes of energy. Choose between a held expression and a cut in motion. Test time alone, then camera, then transition.

| Cue | Technique | Check |
| --- | --- | --- |
| Eyes meet on a drum | Quick approach and a gentle release | Visible micro-motion after the hit |
| A single reversible turn | Forward then reverse, easing at the pivot | One direction change and no duplicated pause |
| A new shot appears just before the drum | [Cut early and rebound on the beat](speed.md#cut-early-and-rebound-on-the-beat). Time the camera push independently of the replay pivot | For a double bounce, isolate the original motion and the added zoom |
| A pull toward the face | `mirror-in` with a small push at reversal | Peak zoom and slowest action coincide |
| The scene opens outward | `mirror` or a pull | No unintended second bounce |
| Short impact | `recoil` or `freeze` | Room for recovery and readable contact |
| Head lifts into an orbit | `lift` or `orbit` | Original perspective supports the move |
| Match several people | `relay` using eyes or hands | Same angle, scale, direction and phase |
| A circle becomes a new scene | Pupil or shape mask | Finish coverage before revealing the next shot |
| A quiet phrase | Hold or slight push | Preserve stillness and eye contact |

Prefer a naturally rotating shot for parallax. A replay needs physically plausible reversal. Avoid reversing irreversible events, dialogue, gravity-driven debris or lip sync without intention. At the turn, inspect the last forward frame and first backward step for a speed jump. For a whip, match exit direction to entry. For impossible matches replace the source.

## Local trial

From a working directory with cleared audio and silent single shots, save `shots.json`. The audio must cover the final exclusive boundary.

```json
[
  {"start":0,"end":88,"source":"lift.mp4","scene":"lift","effect":"lift","sourcePivot":24,"pivot":45},
  {"start":88,"end":116,"source":"turn.mp4","scene":"turn","reversible":true,"effect":"mirror-in","amount":0.16},
  {"start":116,"end":145,"source":"dance.mp4","scene":"spin","direction":"left"}
]
```

```sh
vcut fx list
vcut fx plan music.mp4 --shots shots.json --output pass01 --fps 60 --run
vcut interpolate lift.mp4 test.mp4 --engine anime --style 2d --motion pass01/shot-001.json --fps 60 --draft --run
```

Check `pass01/plan.json` before the last command. Inspect status, reason, effect, analysis.keys and cuts. Use the motion filename in the report. Use compactSource when present. Replace review items or plan the required composite separately. Keep the original audio and check [speed](speed.md) before finishing.

## Keep a local notebook

From the skill folder run `python3 scripts/effect_log.py show`. The [notebook](../scripts/effect_log.py) uses ANIMEFLOW_EFFECTS_HOME or ~/.local/share/animeflow/effects. For a real experiment replace all example data below. Distinguish observed, tested, approved and rejected.

```sh
python3 scripts/effect_log.py add --effect mirror-in --scene turn --version trial-02 --frames 210:238 --issue "Hard reversal" --change "Align push peak to pivot" --tool "vcut fx" --evidence "Reviewed both sides of pivot" --status tested
```

Record source and output rates, cue, gesture, edge cases, actual observations and failure conditions. Keep private names and files local.
