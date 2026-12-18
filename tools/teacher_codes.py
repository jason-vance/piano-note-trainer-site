#!/usr/bin/env python3
"""Teacher access codes for the Android app: makes, adds, removes and checks them.

The site serves teacher-codes.txt, one SHA-256 hash per line. The Android app downloads it
when someone types a code, hashes what they typed the same way, and unlocks if it matches.
The file only holds hashes, so reading it gives no codes away. A code typed into the app
is never sent anywhere.

Keep your own private list of which teacher got which code: the public file can't say.
Removing a code stops new unlocks with it; phones it already unlocked stay unlocked.

  python3 tools/teacher_codes.py new            # a random 10-character code, added
  python3 tools/teacher_codes.py add MSRIVERA   # a code you choose (make it hard to guess)
  python3 tools/teacher_codes.py remove CODE
  python3 tools/teacher_codes.py check CODE
  python3 tools/teacher_codes.py count

Then commit and push teacher-codes.txt. GitHub Pages takes a minute or two to update.
Must match TeacherCodes.kt in the Android app (SALT and normalize).
"""
import hashlib
import pathlib
import re
import secrets
import sys

FILE = pathlib.Path(__file__).resolve().parent.parent / "teacher-codes.txt"
SALT = "pianonotetrainer-teacher-code:"
# No 0/O, 1/I/L, so codes are easy to read aloud and type.
ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
HEADER = """# Piano Note Trainer teacher access codes, as SHA-256 hashes (one per line).
# Made with tools/teacher_codes.py. Lines starting with # are ignored.
"""


def normalize(code: str) -> str:
    """Upper case, letters and digits only: "ms-rivera 7" and "MSRIVERA7" are the same code."""
    return re.sub(r"[^A-Z0-9]", "", code.upper())


def digest(code: str) -> str:
    return hashlib.sha256((SALT + normalize(code)).encode()).hexdigest()


def read() -> list[str]:
    if not FILE.exists():
        return []
    return [l.strip() for l in FILE.read_text().splitlines() if l.strip() and not l.startswith("#")]


def write(hashes: list[str]) -> None:
    FILE.write_text(HEADER + "".join(h + "\n" for h in hashes))


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] not in ("new", "add", "remove", "check", "count"):
        sys.exit(__doc__)
    command, args = sys.argv[1], sys.argv[2:]
    hashes = read()
    if command == "count":
        print(f"{len(hashes)} codes in {FILE.name}")
        return
    if command == "new":
        code = "".join(secrets.choice(ALPHABET) for _ in range(10))
    else:
        if len(args) != 1:
            sys.exit(f"usage: teacher_codes.py {command} CODE")
        code = args[0]
    if len(normalize(code)) < 6:
        sys.exit("A code needs at least 6 letters or digits.")
    h = digest(code)
    if command == "check":
        print("valid" if h in hashes else "not in the list")
    elif command == "remove":
        if h not in hashes:
            sys.exit("That code isn't in the list.")
        write([x for x in hashes if x != h])
        print(f"Removed. {len(hashes) - 1} codes left. Commit and push teacher-codes.txt.")
    else:
        if h in hashes:
            sys.exit("That code is already in the list.")
        write(hashes + [h])
        print(f"Added {normalize(code)}. Commit and push teacher-codes.txt.")


if __name__ == "__main__":
    main()
