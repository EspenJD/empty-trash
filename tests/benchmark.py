"""Compare two revisions on the same disposable, local-only trash folders."""
import argparse
import os
from pathlib import Path
from statistics import median
import subprocess
import tempfile
from time import perf_counter

CURRENT = Path(__file__).resolve().parents[1] / "empty-trash"


def fixture(root, folders, items, children):
    paths = []
    for i in range(folders):
        trash = root / str(i) / ("Trash" if i % 2 else ".Trash")
        paths.append(str(trash))
        folder = trash / "files" if i % 2 else trash
        folder.mkdir(parents=True)
        for j in range(items):
            item = folder / f"item {j:05}"
            if children:
                item.mkdir()
                for k in range(children):
                    (item / str(k)).touch()
            else:
                item.write_bytes(b"x" * (1 + j % 6))
    return os.pathsep.join(paths)


def compare(args, root, paths):
    env = dict(os.environ, EMPTY_TRASH_TEST_DIRS=paths, EMPTY_TRASH_HOSTS=os.devnull,
               HOME=str(root), XDG_DATA_HOME=str(root), LC_ALL="C", NO_COLOR="1")
    times = [[], []]
    programs = [args.baseline.resolve(), CURRENT]
    expected = None
    # Warm both revisions, then alternate which goes first.
    for trial in range(args.runs + 1):
        for idx in (0, 1) if trial % 2 else (1, 0):
            start = perf_counter()
            output = subprocess.check_output(
                [args.bash, programs[idx], "--list", "local"], env=env, stdin=subprocess.DEVNULL
            )
            elapsed = 1000 * (perf_counter() - start)
            if expected is None:
                expected = output
            if output != expected:
                raise SystemExit(f"{root.name}: list output differs between runs")
            if trial:
                times[idx].append(elapsed)
    return median(times[0]), median(times[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", nargs="?", type=Path,
                        help="previous empty-trash script (default: local Git tag v0.1.2)")
    parser.add_argument("--bash", default="bash", help="Bash executable for both versions")
    parser.add_argument("--runs", type=int, default=9, help="timed runs per version")
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be positive")
    print(f"Median of {args.runs} runs in ms      baseline    current    speedup")
    with tempfile.TemporaryDirectory() as tmp:
        if args.baseline is None:
            args.baseline = Path(tmp) / "baseline"
            args.baseline.write_bytes(subprocess.check_output(
                ["git", "show", "v0.1.2:empty-trash"], cwd=CURRENT.parent
            ))
        for name, folders, items, children in [
            ("Empty", 1, 0, 0),
            ("Six files", 1, 6, 0),
            ("4,500 files", 1, 4500, 0),
            ("12 folders with 300 files", 1, 12, 300),
            ("Five trash folders", 5, 25, 0),
        ]:
            root = Path(tmp) / name
            paths = fixture(root, folders, items, children)
            old, new = compare(args, root, paths)
            print(f"{name:<28} {old:9.1f} {new:10.1f} {old / new:9.2f}x", flush=True)


if __name__ == "__main__":
    main()
