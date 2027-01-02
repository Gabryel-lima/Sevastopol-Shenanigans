@echo off
rem Instala o mod desta pasta. Igual em todos os mods: o nome vem da propria pasta.
for %%I in ("%~dp0.") do call "%~dp0..\..\mod.cmd" install -Mod "%%~nxI" %*
pause
