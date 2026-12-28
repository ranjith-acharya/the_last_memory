# Start here: moving to the new laptop

Follow the steps in order. Tick each one as you go.

## 1. Install these programs

- [ ] **Python 3.12** from python.org. Tick **"Add python.exe to PATH"** in the installer.
- [ ] **Git** from git-scm.com
- [ ] **VS Code**, with the **Claude Code** extension
- [ ] The latest **NVIDIA driver** from nvidia.com

Keep about 20 GB of disk space free.

## 2. Get the project

Open PowerShell in the folder where you keep your projects:

```
git clone -b film/prologue-dialogue https://github.com/ranjith-acharya/the_last_memory.git
```

The `-b film/prologue-dialogue` part matters. Without it you get an almost empty project.

## 3. Let Claude do the rest

Open the `the_last_memory` folder in VS Code, start Claude Code and send this:

> Read CLAUDE.md and START_HERE.md. Set up this laptop by following "First session on a new laptop", check each step, and then continue the work.

## Or set it up yourself

```
cd the_last_memory\cinematic
.\setup.bat
.\setup_voices.bat
.\setup_blender.bat
```

Each script ends with "Ready". Then make these:

| Command | What you get |
|---|---|
| `.\make_film.bat prologue` | The finished prologue: `out\prologue.mp4` |
| `.\make_voices.bat prologue` | The new acted lines: `films\prologue\voices` |
| `.\make_bridge_3d.bat --height 1080` | The 3D bridge scene, without sound: `out\bridge3d.mp4` |

## If something goes wrong

| Problem | What to do |
|---|---|
| `python` is not recognized | Install Python again and tick "Add python.exe to PATH". Then open a new PowerShell window. |
| `setup.bat` is not recognized | Type `.\` in front of it. |
| The folder has only a README | You are on the wrong branch. Run `git switch film/prologue-dialogue`. |
| "Graphics card in use" says Intel | Follow "Laptops with two graphics cards" in `cinematic/README.md`. |
| `setup_voices.bat` stops | Copy the error to Claude. This script has not been tested on an NVIDIA laptop yet. |
| Anything else | Copy the whole error to Claude. |

## Before you delete the old laptop's folder

- [ ] The prologue film plays on the new laptop.
- [ ] You copied `cinematic\out\prologue_v1.mp4` by USB, if you want the first version in full quality. It cannot be made again.
- [ ] You decided if the GitHub repository should be private. It holds the full story with every twist.
