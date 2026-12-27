"""Check SRT subtitles offline. Omit file names to check Git-tracked files."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().with_name("vendor")))
from pruefen import subtitles

MAX_CHARS = 100_000
READING = (17, 36)


def report(path, detail):
    # Quote paths as data. Never print caption text, even on a decode error.
    print("SRT", json.dumps(str(path), ensure_ascii=True), detail)


def candidates(files):
    if files:
        return list(dict.fromkeys(Path(p) for p in files))
    raw = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--", "."], stderr=subprocess.DEVNULL
    )
    return sorted({Path(os.fsdecode(p)) for p in raw.split(b"\0") if p.lower().endswith(b".srt")})


def read_srt(path):
    if path.suffix.lower() != ".srt" or any(p.is_symlink() for p in (path, *path.parents)) or not path.is_file():
        raise ValueError("Expected a regular .srt file, not a link.")
    # Four bytes per Unicode code point, an optional BOM and one byte for overflow.
    with path.open("rb") as stream:
        data = stream.read(4 * MAX_CHARS + 4)
    text = data.decode("utf-8-sig")
    if "\x00" in text or len(text) > MAX_CHARS:
        raise ValueError("Expected UTF-8 SRT with at most 100,000 characters and no NUL bytes.")
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reading", action="store_true",
                        help="also check 2 lines, 36 characters per line and 17 characters/s")
    parser.add_argument("files", nargs="*", help="one or more SRT paths")
    args = parser.parse_args()
    try:
        paths = candidates(args.files)
    except (OSError, subprocess.CalledProcessError):
        print("Run from a Git working tree or supply .srt files.", file=sys.stderr)
        return 2
    if not paths:
        print("No tracked SRT files found. Nothing was checked.")
        return 2

    count = failed = errors = 0
    for path in paths:
        try:
            text = read_srt(path)
        except (OSError, UnicodeError):
            report(path, "Cannot read file as UTF-8.")
            errors += 1
            continue
        except ValueError as exc:
            report(path, str(exc))
            errors += 1
            continue
        blocks, issues = subtitles(text, None, READING if args.reading else None)
        count += blocks
        if issues:
            failed += 1
            for message in issues[:20]:
                report(path, message)
            if len(issues) > 20:
                report(path, f"{len(issues) - 20} more findings")
    print(f"Files: {len(paths)}, parsed cues: {count}, flagged files: {failed}, input errors: {errors}")
    return 2 if errors else int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
