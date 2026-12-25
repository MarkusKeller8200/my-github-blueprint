@echo off
rem Waechter bedienen (README.md), z. B.: waechter.cmd status
set "PYTHON=python"
where py >nul 2>nul && set "PYTHON=py -3"
%PYTHON% "%~dp0waechter.py" %*
