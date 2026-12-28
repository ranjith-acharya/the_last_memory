@echo off
rem Run once on a new computer. Needs Python 3.10 to 3.13 and an internet connection.
cd /d "%~dp0"
python -m venv .venv || goto :failed
.venv\Scripts\python -m pip install -r requirements.txt || goto :failed
if not exist models mkdir models
set FROM=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
if not exist models\voices-v1.0.bin curl -fL -o models\voices-v1.0.bin %FROM%/voices-v1.0.bin || goto :failed
if not exist models\kokoro-v1.0.onnx curl -fL -o models\kokoro-v1.0.onnx %FROM%/kokoro-v1.0.onnx || goto :failed
echo.
.venv\Scripts\python -c "import moderngl, sys; print('Graphics card in use:', moderngl.create_standalone_context().info['GL_RENDERER']); print('Python to set to High performance:', sys._base_executable)" || goto :failed
echo Ready. Make the film with: .\make_film.bat prologue
exit /b 0
:failed
echo Setup stopped because the step above failed.
exit /b 1
