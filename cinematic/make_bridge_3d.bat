@echo off
rem Renders the 20-second 3D bridge scene. If you stop it, running it again continues where it left off.
rem Examples: make_bridge_3d.bat --height 1080          make_bridge_3d.bat --frames 60,158,330
cd /d "%~dp0"
tools\blender\blender.exe -b -P three_d\bridge.py -- --out out\bridge3d %* || exit /b 1
if not exist out\bridge3d\0480.jpg exit /b 0
.venv\Scripts\python -c "import imageio_ffmpeg as f, subprocess as s; s.run([f.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-framerate', '24', '-i', 'out/bridge3d/%%04d.jpg', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', 'out/bridge3d.mp4'], check=True); print('Saved out/bridge3d.mp4')"
