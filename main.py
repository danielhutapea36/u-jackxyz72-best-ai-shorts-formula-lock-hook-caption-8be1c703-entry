#!/usr/bin/env python3
"""Best AI Shorts Formula - Lock Hook, Caption & Retention - make.fun entry.

Writes one text to /output/entry.txt: a compact, repeatable formula
for making AI Shorts of 60 seconds or under, with a hook template for
the first two seconds, a caption system, a second-by-second retention
beat map and a tool chain, applied beat by beat to the example Short
"I Let My AI Farm a Testnet While I Slept".

Gate (RULES.txt, sealed scorer): /output/entry.txt must be UTF-8 text
of 1 to 280 characters, not only whitespace. The entry is a single line,
written with no trailing newline, so the file is exactly 277 bytes.

Python 3.13, standard library only, fully deterministic.
"""

import os
import sys

# The entry: 277 characters, one line. The hook lock names the exact
# first two seconds: the opening frame (phone buzzing at 6am, wallet
# balance ticking up on screen), the first spoken line and the open
# loop it plants (the bot glitched overnight). The caption system gives
# concrete style rules: karaoke (word-by-word) captions, yellow type
# placed low, money in lime so it pops. The retention map lays out the
# beats second by second - the agent's 2am / 3:30 / 5am moves, the one
# failure as the re-hook, the balance now, and the question tomorrow's
# Short answers, looping back to the opening buzz - so the three locks
# carry from one Short to the next in a series. The tool chain names
# the voice (ElevenLabs Adam) and the cutter (CapCut) so the formula
# can be rerun tomorrow and produce the same kind of Short.
LINE = (
    "2s: phone buzz 6am, wallet ticks, 'My bot farmed testnet "
    "till dawn - then it glitched.' Captions karaoke, yellow low, "
    "lime $ pop. 2-9s: 2am buys, 3:30 sells, 5am stakes. 9-18s: "
    "failure rehook. 18-26s: balance. 26-30s: 'Survives tonight?' "
    "loops to buzz. CapCut, ElevenLabs Adam."
)

MAX_CHARS = 280
MIN_CHARS = 1


def validate(text):
    """Check the competition gate. Returns a list of failure reasons."""
    failures = []
    if not isinstance(text, str):
        return ["not a string"]
    if len(text) < MIN_CHARS:
        failures.append("too short: %d characters" % len(text))
    if len(text) > MAX_CHARS:
        failures.append("too long: %d characters (max %d)" % (len(text), MAX_CHARS))
    if not text.strip():
        failures.append("only whitespace")
    if text != text.strip():
        failures.append("leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        failures.append("more than one line")
    if any(ord(ch) < 0x20 and ch not in ("\t",) for ch in text):
        failures.append("control character present")
    if not any(ch.isalpha() for ch in text):
        failures.append("no letters")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        failures.append("not UTF-8 encodable")
    return failures


def write_entry(output_dir):
    """Write the line and prove it with a byte-level read-back check."""
    failures = validate(LINE)
    if failures:
        raise SystemExit("gate failed: " + "; ".join(failures))
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    data = LINE.encode("utf-8")
    with open(path, "wb") as fh:
        fh.write(data)
    with open(path, "rb") as fh:
        back = fh.read()
    if back != data:
        raise SystemExit("read-back mismatch: wrote %d bytes, read %d bytes"
                         % (len(data), len(back)))
    decoded = back.decode("utf-8")
    if decoded != LINE:
        raise SystemExit("read-back text differs from the line")
    print("wrote %s (%d characters, %d bytes)" % (path, len(LINE), len(data)))
    return path


def self_test():
    """Gate test suite. Returns (passed, failed) counts."""
    cases = [
        ("the line itself", LINE, True),
        ("empty", "", False),
        ("whitespace only", "   ", False),
        ("281 characters", "x" * 281, False),
        ("280 chars, no letters", "1" * 280, False),
        ("280 chars with letters", "z" * 279 + "a", True),
        ("1 character", "a", True),
        ("control character", "hello\x01world", False),
        ("trailing space", LINE + " ", False),
        ("leading space", " " + LINE, False),
        ("two lines", "first line\nsecond line", False),
        ("no letters", "12345 !@#$%", False),
        ("line plus newline", LINE + "\n", False),
        ("tab inside", "a\tb", True),
    ]
    passed = 0
    failed = 0
    for name, text, should_pass in cases:
        failures = validate(text)
        ok = (not failures) == should_pass
        status = "PASS" if ok else "FAIL"
        if ok:
            passed += 1
        else:
            failed += 1
        print("[%s] %-26s expected %s, got %s%s"
              % (status, name, "pass" if should_pass else "reject",
                 "pass" if not failures else "reject",
                 (" (" + "; ".join(failures) + ")") if failures else ""))
    print("self-test: %d passed, %d failed" % (passed, failed))
    return passed, failed


def main(argv):
    if "--self-test" in argv:
        _, failed = self_test()
        return 0 if failed == 0 else 1
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    write_entry(output_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
