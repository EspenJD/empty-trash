# Changelog

## 0.2.0 - 2026-12-27

- Stream disk usage and keep only the five largest entries per folder. Listing no longer sorts the
  entire trash or stores all entry names in the shell.
- Read ownership and folder identity together. Skip unnecessary sudo calls on mounts without trash.
- Count filenames with embedded newlines correctly and display control characters as `?`.
- Skip the deletion prompt on incomplete scans or failed SSH replies. Report failed metadata
  cleanup and expired sudo access instead of claiming success.
- Add a repeatable, list-only benchmark and run tests entirely on disposable folders.
- Refresh the README with a terminal demo, installation steps and troubleshooting advice.

## 0.1.2 - 2026-11-18

- The GitHub account has a new name. The install command, the links and the license line use
  `EspenJD/empty-trash` now. No change in behaviour.

## 0.1.1 - 2026-11-18

- A host that you name on the command line now takes its word `sudo` from the hosts file. Before,
  `empty-trash HOST` used sudo only with `--sudo`, also when the file said `HOST sudo`.
- The last line of the hosts file is read when it has no line end. Before, that host was skipped.

## 0.1.0 - 2026-11-18

First release.

- Lists the trash with sizes, item counts and the five biggest items of each folder.
- Empties only after `y` at a terminal. Without a terminal it only lists. No `--yes` option.
- macOS: `~/.Trash`, the iCloud Drive trash and the trash of each mounted disk.
- Linux: the FreeDesktop.org home trash and the trash of each mounted filesystem.
- Other machines through SSH, from the command line or from a hosts file. Nothing to install there.
- `--sudo` for root's trash and for items that only root can delete.
