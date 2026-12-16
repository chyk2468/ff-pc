@echo off
title Real Cricket Keys
rem Opens the phone screen if needed, then the Real Cricket keys on top of it. Free Fire has its own file and settings.
py -3.11 "%~dp0keymapper\keymapper.py" real-cricket %*
if errorlevel 1 pause
