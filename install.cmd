@echo off
rem Instala um ou mais mods, escolhidos numa lista. Aceita as opcoes do mod.ps1.
call "%~dp0mod.cmd" install %*
pause
