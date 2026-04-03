@echo off

echo Starting PeachBot Full System...

REM Activate venv
call venv\Scripts\activate

REM Run system
python -m launcher.system

pause