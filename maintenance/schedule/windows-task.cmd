@echo off
rem Register a weekly read-only update check (run once as the owner, not as admin).
schtasks /Create /SC WEEKLY /D MON /ST 03:43 /TN "Guardian Update Check" /TR "py -3 -S \"%~dp0..\update_check.py\" --online --plan-dir \"%~dp0..\..\reports\updates\"" /F
