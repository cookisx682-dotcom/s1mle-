@echo off
cd /d "%~dp0"
set "B="
for /d %%D in ("%ProgramFiles%\Blender Foundation\Blender 5.*") do if exist "%%D\blender.exe" set "B=%%D\blender.exe"
if not defined B (
  echo Blender 5.3 sa nenasiel. Stiahni ho z blender.org a nainstaluj.
  pause
  exit /b 1
)
"%B%" -b -P render.py -- test
pause
