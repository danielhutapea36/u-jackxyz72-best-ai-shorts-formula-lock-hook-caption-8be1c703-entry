#!/usr/bin/env python3
"""Entry generator for the make.fun AI Shorts formula bounty.

This program produces a single short text file. The text is a
ready-to-reuse recipe for a sub-60-second AI Short: it pins down
what happens in the opening two seconds, how captions should look,
how the middle beats keep a viewer watching, and which tools to
use so the same shape can be shot again the next day. The recipe
is demonstrated on the example Short about an agent farming a
testnet overnight while its owner sleeps.

Scoring gate, taken from the bounty brief: the file at
``entry.txt`` inside the output folder must hold UTF-8 text
between 1 and 280 characters long, on one line only, with no
surrounding blank space. This script writes the text with no
trailing newline, so the file holds exactly 277 bytes.

Runs on Python 3 with nothing beyond the standard library, and
always produces the same bytes.
"""

import os
import sys

# The recipe, kept as short fragments so each beat stays readable.
# Joined together they form one 277-character line.
FRAGMENTS = [
    "2s: phone buzz 6am, wallet ticks, 'My bot farmed testnet ",
    "till dawn - then it glitched.' Captions karaoke, yellow low, ",
    "lime $ pop. 2-9s: 2am buys, 3:30 sells, 5am stakes. 9-18s: ",
    "failure rehook. 18-26s: balance. 26-30s: 'Survives tonight?' ",
    "loops to buzz. CapCut, ElevenLabs Adam.",
]

FORMULA = "".join(FRAGMENTS)

CHAR_LIMIT = 280
CHAR_FLOOR = 1
OUTPUT_NAME = "entry.txt"


def check_entry(candidate):
    """Return a list of problems with *candidate*, empty when it passes."""
    problems = []
    if not isinstance(candidate, str):
        return ["expected text, got something else"]
    size = len(candidate)
    if size < CHAR_FLOOR:
        problems.append("empty text (%d characters)" % size)
    if size > CHAR_LIMIT:
        problems.append(
            "over the limit: %d characters, limit is %d" % (size, CHAR_LIMIT)
        )
    if candidate.strip() == "":
        problems.append("text is only whitespace")
    if candidate != candidate.strip():
        problems.append("blank space at the start or end")
    if "\n" in candidate or "\r" in candidate:
        problems.append("text spans more than one line")
    for glyph in candidate:
        if ord(glyph) < 0x20 and glyph != "\t":
            # Name the offending code point so a failure is diagnosable
            # instead of just saying some control character is present.
            problems.append("control character U+%04X present" % ord(glyph))
            break
    if not any(glyph.isalpha() for glyph in candidate):
        problems.append("contains no letters")
    try:
        candidate.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("cannot be encoded as UTF-8")
    return problems


def run_checks():
    """Exercise the gate with boundary and hostile inputs. Returns failures."""
    scenarios = [
        ("the formula itself", FORMULA, True),
        ("empty string", "", False),
        ("spaces only", "   ", False),
        ("281 characters long", "x" * 281, False),
        ("280 digits, no letters", "1" * 280, False),
        ("280 characters with a letter", "z" * 279 + "a", True),
        ("single letter", "a", True),
        ("embedded control character", "hello\x01world", False),
        ("space at the end", FORMULA + " ", False),
        ("space at the start", " " + FORMULA, False),
        ("split across two lines", "first line\nsecond line", False),
        ("digits and symbols only", "12345 !@#$%", False),
        ("formula plus a newline", FORMULA + "\n", False),
        ("tab between letters", "a\tb", True),
    ]
    passed = 0
    failed = 0
    for label, sample, should_pass in scenarios:
        issues = check_entry(sample)
        accepted = not issues
        good = accepted == should_pass
        if good:
            passed += 1
        else:
            failed += 1
        detail = (" (" + "; ".join(issues) + ")") if issues else ""
        print(
            "[%s] %-28s wanted %s, saw %s%s"
            % (
                "PASS" if good else "FAIL",
                label,
                "accept" if should_pass else "reject",
                "accept" if accepted else "reject",
                detail,
            )
        )
    print("self-test: %d passed, %d failed" % (passed, failed))
    return passed, failed


def emit(target_dir):
    """Write FORMULA to entry.txt and confirm the bytes round-trip."""
    issues = check_entry(FORMULA)
    if issues:
        raise SystemExit("gate failed: " + "; ".join(issues))
    os.makedirs(target_dir, exist_ok=True)
    destination = os.path.join(target_dir, OUTPUT_NAME)
    payload = FORMULA.encode("utf-8")
    with open(destination, "wb") as handle:
        handle.write(payload)
    with open(destination, "rb") as handle:
        reread = handle.read()
    if reread != payload:
        raise SystemExit(
            "round-trip mismatch: wrote %d bytes, read back %d bytes"
            % (len(payload), len(reread))
        )
    if reread.decode("utf-8") != FORMULA:
        raise SystemExit("round-trip text does not match the formula")
    print(
        "wrote %s (%d characters, %d bytes)"
        % (destination, len(FORMULA), len(payload))
    )
    return destination


def entry_point(argv):
    if "--self-test" in argv:
        _, failures = run_checks()
        return 0 if failures == 0 else 1
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    emit(folder)
    return 0


if __name__ == "__main__":
    sys.exit(entry_point(sys.argv[1:]))
