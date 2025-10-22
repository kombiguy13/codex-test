@echo off
setlocal
set "SCRIPT=%~dp0gui_pushups.py"

rem Prefer the Python launcher if available
where py >NUL 2>&1
if %ERRORLEVEL%==0 (
  py -3 "%SCRIPT%"
  goto :eof
)

rem Fallback to python on PATH
where python >NUL 2>&1
if %ERRORLEVEL%==0 (
  python "%SCRIPT%"
  goto :eof
)

echo Python not found. Install from https://www.python.org/ or via Microsoft Store.
exit /b 1

