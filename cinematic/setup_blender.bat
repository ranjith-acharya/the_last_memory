@echo off
rem Run once to download portable Blender 4.5 for the 3D scenes. Nothing is installed in Windows.
cd /d "%~dp0"
if exist tools\blender\blender.exe goto :ready
if not exist tools mkdir tools
curl -fL -o tools\blender.zip https://download.blender.org/release/Blender4.5/blender-4.5.18-windows-x64.zip || goto :failed
%SystemRoot%\System32\tar.exe -xf tools\blender.zip -C tools || goto :failed
move tools\blender-4.5.18-windows-x64 tools\blender >nul || goto :failed
del tools\blender.zip
:ready
tools\blender\blender.exe --version
echo Ready. Next: .\make_bridge_3d.bat
exit /b 0
:failed
echo Setup stopped because the step above failed.
exit /b 1
