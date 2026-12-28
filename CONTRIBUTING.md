# Make a change

Use this checklist each time you start a task.

## 1. Agree who is editing

Open a [Design task](https://github.com/streit-andrew/WWP_26-27/issues/new?template=design-task.yml),
describe the change, and assign yourself. Check the other open tasks first.
For PCB work, say **"I'm editing the PCB"** on the task and coordinate with
anyone already editing it. Only one person edits the PCB at a time. This is
a team agreement; GitHub does not lock the board for you.

## 2. Get the latest design

Save and close KiCad. In GitHub Desktop, select `main`, click **Fetch origin**,
then **Pull origin** if it appears. Finish or save your previous work on its
own branch before switching.

## 3. Create your branch

Choose **Current branch → New branch**. Use a name such as
`andrew/fan-connector`, then click **Create branch**.

## 4. Edit and save

Open the board, make one focused change, and save it. Run KiCad's electrical
rules check (ERC) for schematic changes and design rules check (DRC) for
PCB changes. Explain any remaining findings in the pull request.

## 5. Share your work

In GitHub Desktop:

1. Review the changed-file list.
2. Enter a short summary, such as **Move fan connector away from mounting hole**.
3. Click **Commit to your branch**.
4. Click **Publish branch** for a new branch, or **Push origin** for an existing one.
5. Click **Create Pull Request**, describe the change, and request a teammate's review.

Keep using the same branch to respond to review comments. Save, commit, and
push again; the pull request updates automatically.

## 6. Review and finish

The reviewer opens **Checks → KiCad visual review → Details**. The summary
shows browser previews when the committed images match the current design.
If it says a preview needs refreshing, download the linked report, extract
it, and open the images in `after/` or preview `kicadiff-report.md`.

Check the circuit, layout, and reported ERC/DRC findings. A green visual
review check confirms rendering succeeded; it does not certify the circuit.

After a teammate approves, merge the pull request. Close KiCad, switch to
`main`, and fetch/pull in GitHub Desktop. Close the task and tell the next
editor the PCB is available.

## If something conflicts

Pause and coordinate with the other editor. Pick one person to reconcile the
design in KiCad and check the result together. Avoid accepting both sets of
conflicting PCB text changes without checking the actual board.

## What belongs in the repo?

Save the project, schematic, PCB, and any new custom libraries or required
models. Keep library paths relative to the project. Existing ignore rules
handle edit locks, local settings, autosaves, and backups.

Before updating the PCB from this test schematic, ask the board owner to
review its existing [custom footprint assignments](hardware/main-board/README.md#open-in-kicad).
