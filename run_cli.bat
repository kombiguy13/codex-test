@echo off
setlocal
set "SCRIPT=%~dp0pushups.py"

where py >NUL 2>&1
if %ERRORLEVEL%==0 (
  py -3 "%SCRIPT%"
  goto :eof
)

where python >NUL 2>&1
if %ERRORLEVEL%==0 (
  python "%SCRIPT%"
  goto :eof
)

echo Python not found. Install from https://www.python.org/ or via Microsoft Store.
exit /b 1

