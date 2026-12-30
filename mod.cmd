@echo off
rem Atalho: evita digitar -ExecutionPolicy toda vez. Uso: mod status | backup | install | update ...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0mod.ps1" %*
exit /b %ERRORLEVEL%
