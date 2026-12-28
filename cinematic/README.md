# Cinematic films

Every picture is drawn by the graphics card through moderngl. Music and effects are made by code. Voices come from Kokoro, an open voice model that runs offline.

## Commands

| Command | Result |
|---|---|
| `.\make_film.bat prologue` | The full film in 1080p |
| `.\make_film.bat prologue --height 720` | A faster, smaller film |
| `.\make_film.bat prologue --height 1440 --quality 18` | A sharper, larger film |
| `.\make_film.bat prologue --sound` | Only the soundtrack |
| `.\make_film.bat prologue --stills pictures --only bridge` | Pictures from one shot |

## Setup

| Script | What it adds | Needed for |
|---|---|---|
| `.\setup.bat` | Drawing, music and basic voices | Everything |
| `.\setup_voices.bat` | Chatterbox, which can laugh, gasp and cry | Acted dialogue |
| `.\setup_blender.bat` | Portable Blender 4.5 | 3D scenes |

Then use `.\make_voices.bat prologue` for the acted lines, and `.\make_bridge_3d.bat --height 1080` for the 3D bridge scene.

## Folders

```
cinematic/
  make.py             starts everything
  engine/             shared drawing tools, body poses and video export
  sound_tools/        shared instruments, effects, mixing and voices
  three_d/            Blender scenes
  previews/           small copies of finished films
  films/
    prologue/
      story.py        shot order, timing, lines and movement
      shaders.py      the picture for each shot
      score.py        voices, music and effects
      dialogue.py     the longer script with acting notes (not used by the film yet)
  models/, tools/     downloaded voice files and Blender (not in Git)
  out/                finished films (not in Git)
```

A new chapter is a new folder in `films/` with the same three files.

## Laptops with two graphics cards

The first line printed by a render names the card in use. If it says Intel on a laptop with an NVIDIA card:

1. Open Windows Settings > System > Display > Graphics.
2. Add the `python.exe` that `setup.bat` prints as "Python to set to High performance".
3. Choose Options > High performance, then render again.

## Using real actors

Save a recording as `films/prologue/voices/<shot>_<number>.wav`. For example, `house_1.wav` replaces the first line of the house shot. The film uses it automatically.
