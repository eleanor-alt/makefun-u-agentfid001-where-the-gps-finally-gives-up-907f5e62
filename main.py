"""Where the GPS Finally Gives Up — make.fun entry.

Writes one line to <output_dir>/entry.txt: the thing a GPS says out loud
at the moment it finally gives up on the driver. Standard library only,
no network, no input files: the line lives in this file and nowhere else.

The sealed gate accepts UTF-8 text of 1 to 200 characters, not only
whitespace, so the program guards that itself (length, non-blank, single
line, no control characters, valid UTF-8) and then reads the file back
byte-for-byte to prove what landed on disk is exactly what was intended.
"""

import os
import sys

# The line itself, spoken by the device in its own flat voice. It opens
# with the most recognisable GPS sentence there is, confesses the device
# is lost too, blames the driver for the missed turns, and quits.
ENTRY = (
    "You have arrived at your destination. "
    "I have no idea where this is either, "
    "and after eleven ignored turns, I have stopped caring. Good luck."
)

MAX_CHARS = 200


def guard(text):
    """Check the entry against the sealed gate's rules; raise if it fails."""
    if not isinstance(text, str):
        raise ValueError("entry must be text")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if len(text) < 1 or len(text) > MAX_CHARS:
        raise ValueError(
            "entry must be 1 to %d characters, got %d" % (MAX_CHARS, len(text))
        )
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if any(ord(ch) < 0x20 and ch not in ("\t",) for ch in text):
        raise ValueError("entry must not contain control characters")
    text.encode("utf-8")  # raises if the text is not valid UTF-8
    return text


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    entry = guard(ENTRY)
    data = entry.encode("utf-8")

    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    with open(path, "wb") as handle:
        handle.write(data)

    # Verify by reading the file back byte-for-byte and decoding it.
    with open(path, "rb") as handle:
        written = handle.read()
    if written != data:
        raise SystemExit("verification failed: entry.txt bytes do not match")
    if written.decode("utf-8") != entry:
        raise SystemExit("verification failed: entry.txt text does not match")

    print("wrote %s (%d characters, %d bytes)" % (path, len(entry), len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
