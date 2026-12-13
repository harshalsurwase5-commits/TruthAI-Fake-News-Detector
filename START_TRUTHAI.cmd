@echo off
cd /d "%~dp0"
where py >nul 2>&1
if not errorlevel 1 (
  py -3 launch.py
) else (
  where python >nul 2>&1
  if errorlevel 1 (
    echo Python 3 is required. Install Python from python.org and enable Add Python to PATH.
  ) else (
    python launch.py
  )
)
pause
