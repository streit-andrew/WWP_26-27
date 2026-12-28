# Owner setup and maintenance

## Before inviting the team

1. Review and merge [setup PR #1](https://github.com/streit-andrew/WWP_26-27/pull/1)
   so the project and guides are on `main`.
2. In repository **Settings → Collaborators**, invite each teammate's GitHub
   username. They need to accept the invitation before publishing branches.
3. Share the [new teammate guide](../START-HERE.md). Each teammate should open
   both the schematic and PCB before starting design work.
4. Agree who reviews pull requests and who currently has the PCB. Keep that
   information in the relevant design task.
5. If your GitHub plan supports it, require pull requests and one approval on
   `main`. Set this separately in repository settings.

These files do not send invitations, merge the PR, or change repository rules.

## Refresh browser previews

After a design change, download that PR's latest `main-board-diff-pr-<number>`
artifact from Actions. Extract it and copy these two combined images:

| Artifact file | Repository destination |
| --- | --- |
| `after/hardware_main-board_WT-2027.kicad_sch.png` | `assets/kicad-preview/sch.png` |
| `after/hardware_main-board_WT-2027.kicad_pcb.png` | `assets/kicad-preview/pcb.png` |

Commit the refreshed images to the design branch in GitHub Desktop and push.
The next run checks that the snapshots match. Normal contributors can make
their design changes without managing these images; the owner can refresh
them before merging. Actions currently has read-only access and does not
commit updates automatically.

## Detailed workflow reference

KiCad 10 team workspace: edit locally in KiCad, share changes through GitHub,
and review schematic and PCB differences with kicadiff.

[Preview the schematic and PCB in your browser](../hardware/main-board/README.md#browser-previews).

## One-time setup

1. The repository owner adds teammates through repository **Settings >
   Collaborators** (the access label can vary by account). Each teammate
   accepts the invitation.
2. Everyone installs the same KiCad 10 release and GitHub Desktop, signs in,
   then uses **File > Clone repository > URL** with
   `https://github.com/streit-andrew/WWP_26-27`.
3. Keep the clone in an ordinary local folder outside OneDrive, Dropbox, or
   another live file-sync folder. GitHub Desktop handles synchronization.
4. Open `hardware/main-board/WT-2027.kicad_pro` from this clone. The supplied
   Windtunnel-2027 design is included as the first test project.
5. Keep custom symbol/footprint libraries and required models in the repo.
   Use project-relative paths (`${KIPRJMOD}` where appropriate), so a teammate
   can open the design without your personal library folders.
6. Check that GitHub Actions is enabled and that repository/organization
   policies permit the actions used in `.github/workflows/kicad-diff.yml`.

## Everyday workflow with GitHub Desktop

1. Agree on the task in a GitHub issue. Claim the PCB or schematic sheet you
   will edit. Keep one active editor per PCB; split schematics into separate
   hierarchical sheets when the circuit structure supports it.
2. Save and close KiCad before switching branches. In GitHub Desktop, switch
   to `main`, choose **Fetch origin**, then **Pull origin** if offered.
3. Create a short-lived branch, for example `andrew/power-input`.
4. Open the project in KiCad and make a focused change. Save it and run ERC
   and/or DRC as applicable.
5. Review GitHub Desktop's changed-file list. Include `.kicad_pro`,
   `.kicad_sch`, `.kicad_pcb`, all subsheets and necessary library files.
   Machine-local settings, locks and backups are ignored automatically.
6. Commit with a clear message, **Publish branch** or **Push origin**, then
   **Create Pull Request**. Fill in the checklist and request a teammate's
   review.
7. In the PR's **Checks**, open **KiCad visual review**. Download the
   `main-board-diff-pr-<number>` artifact from the associated Actions run for
   the full report and images. Extract the entire ZIP together; use a Markdown
   preview for `kicadiff-report.md` or inspect the PNG files. The Actions run
   summary uses hosted PNG previews when the committed snapshots match the
   newly rendered images. The project README also shows those snapshots;
   refresh them after design changes. Artifacts are retained for 14 days.
8. After approval, merge the PR. Everyone pulls the updated `main` before
   starting another change. Coordinate again before handing the PCB to the
   next editor.

Git and kicadiff do not provide simultaneous live editing or automatic safe
merging of circuits. KiCad lock files are local and are ignored by Git, so
they do not reserve a board across teammates' computers. If two branches
change the same board and conflict, choose one person to reconcile the
design in KiCad, then run checks and review the result again. Do not blindly
accept both sets of text changes.

## What the automation does

The workflow runs on pull requests and compares the PR base and head commits
using kicadiff 0.2.0 and KiCad 10. It renders the project in
`hardware/main-board/`, publishes an Actions summary, and uploads the full
report. It uses read-only repository access. The committed PNGs in
`assets/kicad-preview/` provide browser previews in the project README. The
Actions summary displays them only when they match the newly rendered images;
otherwise it asks the reviewer to use the current artifact. Fork pull requests
use downloadable artifacts only. The workflow does not push commits, post
comments, or edit PR descriptions.

The supplied Windtunnel-2027 schematic, PCB, custom libraries, and individual
3D models are included as the first test project. Its introduction is compared
against a base with no board, so the first report shows newly added content.
Subsequent board edits can show before/after differences. A successful render
is not an ERC/DRC pass; those checks remain part of the review checklist.

If your project lives elsewhere, update the action's `path` and both
`hashFiles` conditions. For multiple boards, add a separate action step per
project with distinct output directories and artifact names. If deleting an
entire project, review that removal manually; the existence condition skips
rendering when there are no target schematic or board files.

The workflow runs on every PR so a future required check does not stay
pending merely because a path filter excluded a documentation change.
Currently it renders the main board whenever that project exists, even on
documentation-only PRs.

## Repository owner settings

Use a rule for `main` that requires pull requests and at least one teammate's
approval, if the repository's GitHub plan supports it. Disable force pushes
and branch deletion. After a successful real board run, consider requiring
the **KiCad visual review** check. Do not treat it as electrical validation.
Settings and collaborator invitations must be configured separately; the
files in this setup do not change GitHub repository settings.

## References

- [kicadiff documentation](https://github.com/sksat/kicadiff)
- [Pinned action inputs](https://github.com/sksat/kicadiff/blob/v0.2.0/action.yml)
- [Clone with GitHub Desktop](https://docs.github.com/en/desktop/adding-and-cloning-repositories/cloning-and-forking-repositories-from-github-desktop)
- [Manage repository access](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/managing-teams-and-people-with-access-to-your-repository)
- [Protected branch availability and settings](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
