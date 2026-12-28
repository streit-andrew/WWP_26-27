@echo off
setlocal
set "board_project=%~dp0hardware\main-board\WT-2027.kicad_pro"
if not exist "%board_project%" (
  echo The KiCad project is missing. Check that you cloned the complete repository.
  pause
  exit /b 1
)
start "" "%board_project%"
