#!/usr/bin/env bash
set -euo pipefail

{
  echo '## KiCad browser previews'
  echo
  printf '[Download the complete report and layer images](%s)\n\n' "$ARTIFACT_URL"
} >> "$GITHUB_STEP_SUMMARY"

# Fork pull requests keep their reports in artifacts. The pull_request event
# provides a read-only token for forks; no privileged event or extra token is used.
if [[ "$HEAD_REPO" != "$REPOSITORY" ]]; then
  echo 'For fork pull requests, download the artifact to view the new design.' >> "$GITHUB_STEP_SUMMARY"
  exit 0
fi

preview_dir=assets/kicad-preview
preview_sha=$(git rev-parse HEAD)
image_base="https://raw.githubusercontent.com/$REPOSITORY/$preview_sha/$preview_dir"
{
  echo 'Open the project README on this branch for the same previews.'
  echo
  for kind in sch pcb; do
    if [[ "$kind" == sch ]]; then label=Schematic; else label=PCB; fi
    source_png="$REPORT_DIR/after/hardware_main-board_WT-2027.kicad_${kind}.png"
    if [[ -f "$source_png" && -f "$preview_dir/$kind.png" ]] && cmp -s "$source_png" "$preview_dir/$kind.png"; then
      printf '### %s\n\n![%s](%s/%s.png)\n\n' "$label" "$label" "$image_base" "$kind"
    else
      printf '**%s preview needs refreshing.** Download the artifact for the current image; the committed README snapshot may be older.\n\n' "$label"
    fi
  done
  echo 'These images show the current design. Use the report artifact for the full change comparison and individual PCB layers.'
} >> "$GITHUB_STEP_SUMMARY"
