@echo off
title Free Fire Keys
rem Opens the phone screen if needed, then the keyboard buttons on top of it.
py -3.11 "%~dp0keymapper\keymapper.py" %*
if errorlevel 1 pause
