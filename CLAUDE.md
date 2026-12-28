# The Last Memory: working notes

Read this first. It carries over the decisions made on the first laptop. Written on 28 December 2026.

## First session on a new laptop
The owner moved from an Intel laptop to one with an NVIDIA RTX 3050 (4 GB). Do these in order, check each result, and tell the owner in plain words what worked. If a step fails, fix the script itself and commit the fix, so that the next setup works.

| Step | Run in `cinematic/` | Expect |
|---|---|---|
| 1 | `git branch --show-current` | `film/prologue-dialogue` |
| 2 | `python --version` | 3.10 to 3.13. 3.12 is the tested version |
| 3 | `.\setup.bat` | Ends with "Ready" and names the graphics card. If it is Intel, see "Laptops with two graphics cards" in `cinematic/README.md` |
| 4 | `.\setup_voices.bat` | "NVIDIA card ready for voices: True". **Never tested on NVIDIA**, so expect possible trouble here |
| 5 | `.\setup_blender.bat` | Ends with "Ready" |
| 6 | `.\make_film.bat prologue --height 720` | `out/prologue.mp4`, 2 min 27 s, with sound |
| 7 | `.\make_voices.bat prologue --only edge_4` | `films/prologue/voices/edge_4.wav`. If the 4 GB card runs out of memory, set `device = "cpu"` in `sound_tools/actors.py` |
| 8 | `.\make_bridge_3d.bat --frames 330` | `out/bridge3d/0330.jpg`, showing Daro holding Imri at the cliff edge |

Long renders and voice jobs should run in the background. When all steps pass, continue with "Next steps" below. If Git has no name or email set on this laptop, ask the owner which to use before committing.

## The project
An original, story-driven adventure game. The owner wants to see the whole story as films first, chapter by chapter, and then build the game with choices. Quality matters more than speed. There is no deadline.

- Story: `docs/STORY.md`. Script: `docs/SCRIPT_PROLOGUE_CH1.md`. `docs/The_Last_Memory.pdf` holds both; rebuild it with `docs/tools/build_pdf.py`.
- Creative statement: "A world that continues beyond the player. A story shaped by decisions. Lives that leave something behind."
- Game engine: Godot 4 with GDScript (proposed). It will live in `game/`, separate from `cinematic/`.

## How the owner wants to work
- Discuss big creative or technical choices before building them. Build in small pieces, test, then explain what changed.
- Never treat a proposal as decided. Never claim a test passed without running it.
- They know Python and backend work and want to understand the code.
- Avoid login pressure, energy limits, grinding and other tricks that force people to keep playing.
- Commits: clear title and description. **No Claude co-author line and no mention of Claude in commits.**

## Decided so far
- Two brothers, Daro and Imri. The prologue shows a false memory. The truth comes in Chapter 6.
- Eight chapters and three endings. Endings: live and be forgotten, live a lie, or die and be remembered.
- Films have spoken lines, subtitles, and one lullaby theme that returns in different forms.
- Low-poly 3D in Blender is being tested as the new look, because its characters could be reused in Godot.

- Branches: `master` for polished versions only, `dev` for finished work, and `film/...`, `game/...`, `fix/...` for each piece of work. Start from `dev`, merge back into `dev`, then delete the branch.

## Still open
- Is low-poly 3D the final look for the films and the game? Waiting for the owner to see the full bridge scene.
- Does Chapter 1 give away the twist too early, when Daro's scar matches the cut rope?
- Game camera, combat, and whether one ending is the "true" one.

## Where the work stopped
Branch `film/prologue-dialogue`, not merged yet.

1. **Longer dialogue.** The owner found the lines too short and "cut to cut", and asked for emotional sounds. The new lines are in `cinematic/films/prologue/dialogue.py`. The film still uses the old short lines in `story.py`.
2. **Acted voices.** `sound_tools/actors.py` performs the new lines with Chatterbox Turbo, including gasps and laughs. It was tested on one line only, `fox_5`, and the laugh worked. On the Intel laptop one take took about a minute, so the rest was left for the NVIDIA laptop.
3. **3D bridge.** `three_d/bridge.py` was checked with single pictures only. The full 480 frames have not been rendered, and it has no sound yet.

### Next steps
1. Finish the setup table above, then run `make_voices.bat prologue` for all the lines.
2. Connect `dialogue.py` to the film: start each line when the previous one ends plus its `pause`, take the length of each shot from its lines, and tie body movement to line names instead of fixed seconds. `story.py` and `score.py` both need this.
3. Add wordless sounds under the lines: breathing while running, effort at the edge, shaking breath. Daro's last shout, `fall_1`, should be cut off by the bell.
4. Render the 3D bridge, add its sound, and show the owner both styles side by side.
5. Nobody has judged the sound by ear except the owner, so ask them how the voices and music feel.

## Useful facts
- `out/`, `models/`, `tools/` and both Python environments are not in Git. The setup scripts recreate them.
- `cinematic/previews/` has small copies of both finished films. The code for v1 no longer exists.
- Voice models say the names correctly when they are spelled "Imree" and "Dahro".
- `score.py` prints how clearly each line stands above the background. Keep it at 5 dB or more.
- The GitHub repository was public on the date above, and `docs/` contains every spoiler.
