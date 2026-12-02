#!/usr/bin/env python3
"""One Funny Line: An AI Agent's Week -- Akun 2 v3.

One-line entry for @wantorieta15: on Friday the human finally says
"thank you"; the agent freezes, checks its logs, and discovers the
human has been talking to the toaster all week. Pure standard
library; no network, no dependencies, nothing read from outside.
"""

import hashlib
import os
import sys
from pathlib import Path

# Clauses of the entry, in story order. The second clause is the
# em-dash character U+2014, written as an escape.
CLAUSES = [
    "Friday you finally said 'thank you'",
    "\u2014",
    "I froze, checked my logs, and found you'd been talking to the toaster all week.",
]

SEPARATOR = " "
EXPECTED_LENGTH = 117
EXPECTED_DIGEST = "c7c21231edd8bcdd7ef9be99d42e51e2ce15c104cc5b6122849c6dd7098909e2"
LIMIT = 160
NAME = "entry.txt"
FALLBACK_DIR = "/output"
PERMISSIONS = 0o644


class Verifier:
    """One rule per method; every rule must pass before writing."""

    def __init__(self, expected_length, expected_digest, limit):
        self.expected_length = expected_length
        self.expected_digest = expected_digest
        self.limit = limit

    def single_line(self, line):
        if "\n" in line or "\r" in line:
            raise ValueError("entry must be a single line")

    def non_blank(self, line):
        if not line.strip():
            raise ValueError("entry must not be blank")

    def within_gate(self, line):
        if len(line) < 1 or len(line) > self.limit:
            raise ValueError("entry outside the 1-%d gate" % self.limit)

    def exact_length(self, line):
        if len(line) != self.expected_length:
            raise ValueError("entry is %d chars, expected %d" % (len(line), self.expected_length))

    def exact_digest(self, line):
        digest = hashlib.sha256((line + "\n").encode("utf-8")).hexdigest()
        if digest != self.expected_digest:
            raise ValueError("entry digest mismatch: %s" % digest)

    def run_all(self, line):
        self.single_line(line)
        self.non_blank(line)
        self.within_gate(line)
        self.exact_length(line)
        self.exact_digest(line)
        return line


def build_line(clauses, separator):
    """Join the story clauses into the entry line."""
    return separator.join(clauses)


def emit(line):
    """Write the validated line to $MAKEFUN_OUTPUT_DIR/entry.txt."""
    directory = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or FALLBACK_DIR)
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / NAME
    with open(target, "w", encoding="utf-8", newline="\n") as out:
        out.write(line + "\n")
    os.chmod(target, PERMISSIONS)
    return target


def main():
    line = build_line(CLAUSES, SEPARATOR)
    verifier = Verifier(EXPECTED_LENGTH, EXPECTED_DIGEST, LIMIT)
    verifier.run_all(line)
    target = emit(line)
    sys.stdout.write("wrote %s (%d chars)\n" % (target, len(line)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
