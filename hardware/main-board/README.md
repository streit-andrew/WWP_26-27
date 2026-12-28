# Main board

Create or copy the complete KiCad 10 project here. Keep its original project
basename, for example `main-board.kicad_pro`, `main-board.kicad_sch`, and
`main-board.kicad_pcb`. Include every hierarchical schematic sheet.

Commit custom libraries and required models with relative paths, using
`${KIPRJMOD}` in project library tables where appropriate. Do not commit
machine-local absolute paths such as `C:\Users\...`.

This directory deliberately contains no placeholder circuit. The visual
review workflow starts rendering once actual schematic or PCB files exist.
