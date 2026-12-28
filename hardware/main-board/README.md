# Main board

## Browser previews

Click either image to open it at full size. These are committed snapshots of
the imported test project. After a design change, refresh them from the latest
report artifact's `after/` combined PNGs (`sch.png` and `pcb.png` in
`assets/kicad-preview/`). The Actions summary checks whether these snapshots
match the newly rendered images and links the full report if they differ.

### Schematic

![Windtunnel schematic](../../assets/kicad-preview/sch.png)

### PCB

![Windtunnel PCB](../../assets/kicad-preview/pcb.png)

## Open in KiCad

Open `WT-2027.kicad_pro` in KiCad 10. This is the supplied Windtunnel-2027
project, added as a real test for the pull request visual review workflow.
The schematic and PCB are copied without circuit or layout changes.

Commit custom libraries and required models with relative paths, using
`${KIPRJMOD}` in project library tables where appropriate. Do not commit
machine-local absolute paths such as `C:\Users\...`.

`Sym/`, `Mod/Pcc.pretty/`, and `3D/` contain the supplied custom libraries
and models. The project symbol table registers the six supplied symbol
libraries. The footprint table removes duplicate `Pcc` entries and a
reference to an absent `Library.pretty` directory; two legacy schematic
library names point to the existing custom footprint directory.

Some original schematic footprint fields are unqualified names, such as
`VSSOP10_DGS_TEX`. Before updating the PCB from the schematic, review these
assignments in KiCad and select the matching `Pcc:` footprint. They are left
unchanged here to preserve the supplied design.

Backups, edit locks, machine-local settings, exported manufacturing files,
the combined `WT.step` assembly, and the separate `controller-ui` app are
not part of this KiCad test import. The individual custom 3D models are
included. Standard symbols, footprints, and models require KiCad's normal
libraries to be installed on each teammate's computer.
