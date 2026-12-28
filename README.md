# The Last Memory

A story-driven adventure about two brothers, a town that is losing its memory, and what we leave behind.

**New computer?** Follow [START_HERE.md](START_HERE.md).

## What is here

| Folder | Contents |
|---|---|
| `docs/` | The full story, and the script for the prologue and Chapter 1. **Contains every spoiler** |
| `cinematic/` | Python code that makes the story as short films, chapter by chapter |
| `game/` | The Godot game. It will be added when game development starts |

The two code folders do not depend on each other, so work on the films cannot break the game.

## Making the prologue film

On Windows, with Python 3.10 to 3.13 installed:

```
cd cinematic
.\setup.bat
.\make_film.bat prologue
```

`setup.bat` is needed only once and downloads about 350 MB of voice files. The film is saved to `cinematic/out/prologue.mp4`. See [cinematic/README.md](cinematic/README.md) for more.

## Branches

| Branch | Use |
|---|---|
| `master` | Polished versions only. Each one gets a tag, such as `film-prologue-v1.0` |
| `dev` | Everyday development. Finished work is merged here |
| `film/<name>` | One piece of film work, such as `film/chapter-1` |
| `game/<name>` | One piece of game work, such as `game/player-movement` |
| `fix/<name>` | One bug fix |

1. Start each piece of work from `dev`.
2. Merge it back into `dev` when it works, then delete the branch.
3. Merge `dev` into `master` only when the result is polished.
