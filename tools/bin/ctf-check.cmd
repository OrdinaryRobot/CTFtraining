@echo off
setlocal
for %%I in ("%~dp0..\..") do set "ROOT=%%~fI"
"%ROOT%\.venv\Scripts\python.exe" -X utf8 "%ROOT%\scripts\check_repo.py" %*
