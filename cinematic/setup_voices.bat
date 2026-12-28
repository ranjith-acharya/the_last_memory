@echo off
rem Run once, after setup.bat, to use the acting voices. Needs Python 3.10 to 3.13. Downloads several GB.
cd /d "%~dp0"
python -m venv .venv_voice || goto :failed
rem The NVIDIA build of torch. It also works, slowly, without an NVIDIA card.
.venv_voice\Scripts\python -m pip install torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cu124 || goto :failed
rem The watermark library inside chatterbox needs an older setuptools.
.venv_voice\Scripts\python -m pip install chatterbox-tts faster-whisper "setuptools<81" || goto :failed
.venv_voice\Scripts\python -c "import torch; print('NVIDIA card ready for voices:', torch.cuda.is_available())" || goto :failed
echo Ready. Next: .\make_voices.bat prologue
exit /b 0
:failed
echo Setup stopped because the step above failed.
exit /b 1
