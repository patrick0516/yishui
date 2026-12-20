@echo off
rem Start the game on Windows (no editor). Same arguments as run_tests.bat.
setlocal
set "GODOT=%~1"
if "%GODOT%"=="" set "GODOT=%GODOT_BIN%"
if "%GODOT%"=="" set "GODOT=godot"
cd /d "%~dp0..\.."
"%GODOT%" --path .
