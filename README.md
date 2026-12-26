<h1 align="center">empty-trash</h1>

<p align="center">
  <b>See what is in the trash. Then decide.</b><br>
  One Bash command for your Mac, your Linux machine and the hosts you reach with SSH.
</p>

<p align="center">
  <a href="https://github.com/EspenJD/empty-trash/actions/workflows/ci.yml"><img src="https://github.com/EspenJD/empty-trash/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/bash-3.2%2B-4EAA25?logo=gnubash&logoColor=white" alt="Bash 3.2 or newer">
  <img src="https://img.shields.io/badge/platform-macOS%20%7C%20Linux-lightgrey" alt="macOS and Linux">
</p>

<p align="center">
  <img src="docs/demo.svg" width="640" alt="empty-trash lists the trash on this machine and on an SSH host. Each list ends with a question: the first is answered y and emptied, the second is answered n and left as is.">
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#usage">Usage</a> ·
  <a href="#ssh-hosts">SSH hosts</a> ·
  <a href="#safety">Safety</a> ·
  <a href="#troubleshooting">Troubleshooting</a>
</p>

Moving files to the trash gives you time to undo a mistake. When you need the space back,
`empty-trash` shows what you would delete on each machine.

- **Look first.** Each trash folder is listed with its size, item count and five biggest items.
- **Then answer.** Nothing is deleted until you type `y`. Each machine gets its own question.
- **List from scripts.** Use `--list` for unattended runs. There is no `--yes`.
- **Nothing to install on your hosts.** The script sends itself over SSH.

Sizes are disk usage estimates from `du`. Hard links can share a single entry in the count, and
the space you recover can differ from the total shown.

## Install

It is one file. Download it to a folder on your `PATH`:

```bash
mkdir -p ~/.local/bin
curl -fsSL https://raw.githubusercontent.com/EspenJD/empty-trash/main/empty-trash -o ~/.local/bin/empty-trash
chmod +x ~/.local/bin/empty-trash
```

Then take a first look, without deleting anything:

```bash
empty-trash --list
```

To update a downloaded copy, repeat the download and `chmod` commands. For a linked clone,
update the checkout with `git pull --ff-only`.

<details>
<summary>Install from a clone</summary>

```bash
git clone https://github.com/EspenJD/empty-trash.git
mkdir -p ~/.local/bin
ln -s "$PWD/empty-trash/empty-trash" ~/.local/bin/empty-trash
```

</details>

**Requirements:** Bash 3.2 or newer (the version that comes with macOS works) and standard system
tools such as `find`, `du` and `awk`. `ssh` and `sudo` are needed only if you use those features.

## Usage

```bash
empty-trash                 # this machine, then each host in your hosts file
empty-trash --list          # list only, never delete
empty-trash local           # this machine only
empty-trash nas buildbox    # these SSH hosts only
empty-trash --sudo          # also root's trash and items that only root can delete
```

| Option | Effect |
|---|---|
| `-l`, `--list` | List only. Never deletes. |
| `--sudo` | Use `sudo` on every target: adds root's trash, and items in your trash that only root can delete. |
| `-h`, `--help` | Show the help. |
| `-V`, `--version` | Show the version. |

| Exit code | Meaning |
|---|---|
| `0` | No problems. Also when you answer no. |
| `1` | Something needs attention: a host did not answer, a folder could not be read, or an item could not be deleted. |
| `2` | Usage error. |

## SSH hosts

Name hosts on the command line, or list them in `~/.config/empty-trash/hosts`:

```
# one host per line; add "sudo" to use sudo there
nas
buildbox sudo
alex@media-server
```

Use an SSH alias, a hostname or `user@host`. For a custom port or an IPv6 address, define an
alias in `~/.ssh/config`. The host needs Bash and SSH access. It lists its own trash, and the
question appears in **your** terminal. If a host is off, you get a message and exit code `1`, and the
other hosts still run.

**Sudo on a host** must work without a password. The word `sudo` in the file also applies when you
name that host on the command line, if the name is written the same way. With the file above,
`empty-trash buildbox` uses sudo and `empty-trash nas` does not. `--sudo` turns it on for every
target.

## What it empties

| System | Folder | Contents |
|---|---|---|
| macOS | `~/.Trash` | Your trash |
| macOS | `~/Library/Mobile Documents/.Trash` | iCloud Drive trash, when it exists |
| macOS | `/Volumes/<disk>/.Trashes/<uid>` | Your trash on each mounted disk |
| Linux | `~/.local/share/Trash` | Your home trash (`$XDG_DATA_HOME/Trash` if set) |
| Linux | `<mount>/.Trash-<uid>`, `<mount>/.Trash/<uid>` | Your trash on each mounted filesystem |

`--sudo` adds root's own trash, in the home folder and on mounted disks.

On Linux it follows the
[FreeDesktop.org Trash specification](https://specifications.freedesktop.org/trash/latest/):
it clears `files/`, `info/` and the `directorysizes` cache. It also clears `expunged/`, where GNOME
keeps items that it could not delete. The trash folders themselves always stay.

## Safety

> [!WARNING]
> Emptying is permanent. If an item reaches the trash after the list is shown but before you answer,
> it is deleted too.

- **It asks every time.** Only `y` or `Y` deletes. Enter alone means no.
- **It needs a terminal.** If standard input is a pipe or a file, it lists and stops.
- **It skips the prompt after a failed scan.** Resolve the error and list that machine again.
- **It only touches trash folders.** The folder must have a known trash name, must not be a symbolic
  link, and must belong to you or root.
- **It does not follow symbolic links.** A link in the trash is deleted. Its target stays.
- **It stays on the filesystem.** Another filesystem mounted inside an item is not entered, when
  your `rm` supports `--one-file-system` or `-x`.
- **It reports what is left.** Items that could not be deleted are counted, with exit code `1`.

The prompt protects against accidental deletion. A program with shell access can still open a
terminal of its own and type `y`.

### With a coding agent

Add this to `AGENTS.md`, `CLAUDE.md` or your agent's rules file:

```markdown
Delete with `trash`, never with `rm`. After you trash files, show me the command `empty-trash`.
Never empty the trash yourself.
```

Recent macOS versions include a `trash` command. On Linux, use `gio trash` (GLib) or `trash-put`
from [trash-cli](https://github.com/andreafrancia/trash-cli).

## Troubleshooting

**macOS says "no access" for `~/.Trash`.**
macOS protects the trash folder. Allow access, then run the command again:

- On this Mac: System Settings > Privacy & Security > Full Disk Access, and turn on your terminal app.
- On a Mac you reach with SSH: System Settings > General > Sharing > Remote Login, and turn on
  "Allow full disk access for remote users".

**Some items are "Still there".**
They are locked, in use, or only root can delete them. For root's items, run again with `--sudo`. For
locked items on macOS, empty the trash in Finder.

**Can it run on a schedule without a question?**
No, by design. If every script could empty the trash, it would stop being a safety net. On Linux,
`trash-empty` from trash-cli can do this.

**Does it overwrite the data?**
No. It is a normal delete, not a secure erase.

**Does it work on Windows?**
Only inside WSL, where it works as on Linux.

## Development

```bash
tests/run.sh
```

The tests use fake trash folders in a temporary folder and stand-ins for `ssh` and `sudo`, so they
never touch your real trash. CI runs them on Linux and macOS and checks the code with
[ShellCheck](https://www.shellcheck.net/). Changes are listed in the [changelog](CHANGELOG.md).

### Benchmark a change

Compare your checkout with the local Git tag `v0.1.2` using the same test files. The benchmark runs
`--list local` only. It checks the output, alternates the order and reports median times across
five workloads, from an empty folder to 4,500 files.

```bash
python3 tests/benchmark.py
```

To compare against another version, pass the path to its script as the first argument.

## Similar tools

- [trash-cli](https://github.com/andreafrancia/trash-cli): `trash-put`, `trash-list`, `trash-empty`
  and more for Linux. `trash-empty` can delete by age and without a question.
- [sindresorhus/empty-trash](https://github.com/sindresorhus/empty-trash): a Node.js library with the
  same name. It is a different project.

## Credits

- The [FreeDesktop.org Trash specification](https://specifications.freedesktop.org/trash/latest/),
  for the folder layout on Linux.
- [trash-cli](https://github.com/andreafrancia/trash-cli) by Andrea Francia and its contributors, the
  reference tool for the Linux trash.
- [ShellCheck](https://github.com/koalaman/shellcheck) by Vidar Holen and its contributors.
- Built with help from [Claude Code](https://claude.com/claude-code) and [Codex](https://openai.com/codex/).

## License

[MIT](LICENSE)
