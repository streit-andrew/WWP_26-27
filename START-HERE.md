# Join the Wind Tunnel project

You need a GitHub account, **KiCad 10**, and **GitHub Desktop**.

## 1. Get access

Ask Andrew to invite your GitHub username to `streit-andrew/WWP_26-27`, then
accept the invitation. The owner should merge the setup pull request before
the team starts normal work on `main`.

## 2. Install the two apps

- [KiCad](https://www.kicad.org/download/) — use **version 10** and install
  its standard symbol, footprint, and 3D libraries. Agree on the same release
  with the team.
- [GitHub Desktop](https://desktop.github.com/download/) — sign in with the
  GitHub account that accepted the invitation.

## 3. Get your working copy

In GitHub Desktop:

1. Choose **File → Clone repository → URL**.
2. Paste `https://github.com/streit-andrew/WWP_26-27`.
3. Pick a local folder outside OneDrive or Dropbox, such as
   `C:\Projects\WWP_26-27`, then click **Clone**.
4. Check that **Current branch** is `main`.
5. Choose **Repository → Show in Explorer** (Finder on macOS).

[GitHub's illustrated cloning instructions](https://docs.github.com/en/desktop/adding-and-cloning-repositories/cloning-and-forking-repositories-from-github-desktop).

## 4. Open the board

On Windows, double-click **`Open-board.cmd`** in the cloned folder. If Windows
asks which app to use, select KiCad Project Manager.

You can also open **`hardware/main-board/WT-2027.kicad_pro`** from KiCad.
On first launch, accept KiCad's recommended default library tables.

Open the schematic and PCB from the project manager. When both open, your
setup is ready. Close KiCad before changing Git branches.

## 5. Make your first contribution

Start with a small task. Follow the [daily checklist](CONTRIBUTING.md), then
ask a teammate to review your pull request.

## Something did not work?

| What you see | What to do |
| --- | --- |
| Repository missing or permission denied | Check your GitHub account and accept Andrew's invitation. |
| Only a license file after cloning | The owner still needs to merge the setup PR. For an early test, switch to `setup/kicad-collaboration`, then return to `main` after the PR is merged. |
| File needs a newer KiCad version | Check **Help → About**; this project needs KiCad 10. |
| Missing standard symbols or models | Check that KiCad's standard libraries are installed. |
| GitHub Desktop reports a conflict | Pause and ask the board's current editor to help reconcile it in KiCad. |

When asking for help, include the message or screenshot and the branch name
shown in GitHub Desktop.
