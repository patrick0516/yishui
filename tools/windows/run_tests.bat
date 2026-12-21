@echo off
rem Run all automated tests on Windows.
rem Usage: tools\windows\run_tests.bat "C:\path\to\Godot_v4.7.2-stable_win64_console.exe"
rem Or set GODOT_BIN first. Falls back to "godot" on PATH.
rem Use the *_console.exe build to see the test output.
setlocal
set "GODOT=%~1"
if "%GODOT%"=="" set "GODOT=%GODOT_BIN%"
if "%GODOT%"=="" set "GODOT=godot"
cd /d "%~dp0..\.."
"%GODOT%" --headless --path . --import
"%GODOT%" --headless --path . -s res://tests/run_tests.gd
exit /b %ERRORLEVEL%
