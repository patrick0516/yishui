@echo off
rem 開序章測試關（不用從頭玩）。用法：run_prologue_test.bat [Godot 路徑]，然後選 1、2、3。
rem 也可以直接下指令：godot --path . -- --battle=pro_wei_manor
setlocal
chcp 65001 >nul
set "GODOT=%~1"
if "%GODOT%"=="" set "GODOT=%GODOT_BIN%"
if "%GODOT%"=="" set "GODOT=godot"
cd /d "%~dp0..\.."
echo 1. 韋宅護院（教學）
echo 2. 驛站雷七
echo 3. 青雀號（封燈）
set /p PICK=選哪一場（1-3）：
set "BATTLE=pro_wei_manor"
if "%PICK%"=="2" set "BATTLE=pro_lei_qi"
if "%PICK%"=="3" set "BATTLE=pro_qingque"
"%GODOT%" --path . -- --battle=%BATTLE%
