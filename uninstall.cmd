@echo off
rem Remove um ou mais mods, escolhidos numa lista. Aceita as opcoes do mod.ps1.
call "%~dp0mod.cmd" uninstall %*
pause
