@echo off
setlocal
title Phone Screen
rem Shows the USB-connected Android phone full screen, with mouse and keyboard control.
rem Extra options can be added when running it, for example: "Phone Screen.bat" --max-fps=144

set "SCRCPY="
for /f "delims=" %%F in ('where scrcpy.exe 2^>nul') do if not defined SCRCPY set "SCRCPY=%%F"
if not defined SCRCPY for /f "delims=" %%F in ('dir /b /s "%LOCALAPPDATA%\Microsoft\WinGet\Packages\scrcpy.exe" 2^>nul') do if not defined SCRCPY set "SCRCPY=%%F"
if not defined SCRCPY (
  echo scrcpy is not installed. Run: winget install --id Genymobile.scrcpy --exact
  pause
  exit /b 1
)

rem Use the Android SDK's adb when present, so two adb versions do not fight each other.
if exist "%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe" set "ADB=%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe"

rem Low-delay encoder options. On this phone they cut the video delay from about 79 ms to about 31 ms.
set "FAST=priority=0,latency=1,max-bframes=0,vendor.qti-ext-enc-low-latency.enable=1"

echo Alt+F = full screen on/off    Alt+H = Home    Alt+B = Back    Alt+F4 = close
"%SCRCPY%" --select-usb --window-borderless --stay-awake --video-codec=h265 --video-bit-rate=16M --max-fps=120 --max-size=1920 --video-codec-options=%FAST% --window-title="Phone Screen" %*
if errorlevel 1 (
  echo.
  echo Could not show the phone. Check the cable, unlock the phone, and allow USB debugging.
  pause
)