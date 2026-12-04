@echo off
setlocal
set "SDD_KIT_ROOT=%~dp0.."
where python >nul 2>nul
if errorlevel 1 goto usepy
python "%SDD_KIT_ROOT%\sdd\launcher.py" %*
exit /b %ERRORLEVEL%
:usepy
py -3 "%SDD_KIT_ROOT%\sdd\launcher.py" %*
exit /b %ERRORLEVEL%
