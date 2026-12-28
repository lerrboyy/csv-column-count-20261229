#!/usr/bin/env python3
"""Count CSV fields per line under the brief's quote-flag scanner.

Scanner, per line (flag starts off):
  * a double-quote toggles the flag, except that a double-quote
    immediately followed by another double-quote while the flag is on
    consumes both as one literal quote and leaves the flag on;
  * a comma while the flag is off ends a field.

Why counting quote parity is exactly that scanner:
  The only place the exception can differ from plain toggling is a
  pair of adjacent double-quotes seen while the flag is on.  The
  exception consumes both and leaves the flag on; plain toggling
  would turn it off and straight back on.  No comma can stand
  between two adjacent quotes, so no comma ever observes the
  intermediate state.  A pair seen while the flag is off is open
  then close under both readings.  Hence, at every comma, the flag
  is on exactly when an odd number of double-quotes precede that
  comma on its line, and a comma is a field boundary exactly when
  that number is even.

  Splitting a line on b'"' therefore gives pieces that alternate
  outside / inside / outside / ... the quotes, starting outside.
  The field count is 1 + the commas in the even-indexed pieces.
  This also covers the corners directly: an unclosed quote makes
  every later piece odd-indexed (inside), a doubled quote inside
  quotes inserts an empty inside piece and keeps the following
  text inside, and quotes anywhere in a field count, because
  position within a field never enters the argument.

Everything is bytes: lines end at LF (0x0A) and nowhere else, so
vertical tabs, form feeds, NEL, U+2028/U+2029, NULs, a BOM and
look-alike commas/quotes in other scripts are ordinary bytes that
can never be mistaken for 0x2C or 0x22 (UTF-8 continuation and lead
bytes are all >= 0x80).  Nothing is stripped or trimmed.
"""

import os


# Pre-rendered answers for the counts almost every line has, so the
# output for hundreds of thousands of short lines is one C-level
# map/join instead of hundreds of thousands of int->str calls.
_SMALL_ANSWERS = [str(n).encode("ascii") + b"\n" for n in range(1025)]


def field_count(line: bytes) -> int:
    """Fields in one line (without its LF) by the scanner above."""
    if not line:
        return 1
    if len(line) > 4096 and b'"' not in line:
        # A long quote-free line: count in place instead of letting
        # split() copy the whole line into a one-piece list.  (For
        # short lines the extra scan for a quote costs more than
        # the split it might save, so they go straight to split.)
        return line.count(b",") + 1
    commas = 0
    for piece in line.split(b'"')[0::2]:
        commas += piece.count(b",")
    return commas + 1


def solve(data: bytes) -> bytes:
    """Whole input file -> whole output file."""
    if not data:
        return b""
    lines = data.split(b"\n")
    # Every line ends with an LF, the last one too, and no line
    # follows it: splitting leaves one trailing empty piece that is
    # not a line.  A genuinely empty last line ends the file with
    # two LFs and survives as an empty piece before that one.
    if lines[-1] == b"":
        lines.pop()

    # The counting loop is inlined here, with locals bound once:
    # at 500,000 lines a function call (and attribute lookups) per
    # line is a visible share of the run, and empty lines -- which
    # the largest inputs hold in bulk -- should cost almost
    # nothing.  The logic is field_count's, unchanged.
    counts = []
    append = counts.append
    for line in lines:
        if not line:
            append(1)
        elif len(line) > 4096 and b'"' not in line:
            append(line.count(b",") + 1)
        else:
            commas = 0
            for piece in line.split(b'"')[0::2]:
                commas += piece.count(b",")
            append(commas + 1)

    if max(counts) < len(_SMALL_ANSWERS):
        return b"".join(map(_SMALL_ANSWERS.__getitem__, counts))
    return ("\n".join(map(str, counts)) + "\n").encode("ascii")


def main() -> None:
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    names = sorted(
        name
        for name in os.listdir(input_dir)
        if os.path.isfile(os.path.join(input_dir, name))
    )
    if not names:
        raise SystemExit("no input file found")
    name = names[0]
    with open(os.path.join(input_dir, name), "rb") as handle:
        data = handle.read()

    result = solve(data)

    os.makedirs(output_dir, exist_ok=True)
    # Clear the contents of the output directory, never the
    # directory itself (it may be a mount point).
    for entry in os.listdir(output_dir):
        path = os.path.join(output_dir, entry)
        if os.path.isdir(path) and not os.path.islink(path):
            for inner in os.listdir(path):
                os.unlink(os.path.join(path, inner))
            os.rmdir(path)
        else:
            os.unlink(path)

    stem = name[:-3] if name.endswith(".in") else os.path.splitext(name)[0]
    final_path = os.path.join(output_dir, stem + ".out")
    tmp_path = os.path.join(output_dir, stem + ".out.tmp")
    fd = os.open(tmp_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.fchmod(fd, 0o644)
        view = memoryview(result)
        while view:
            written = os.write(fd, view)
            view = view[written:]
    finally:
        os.close(fd)
    os.replace(tmp_path, final_path)
    os.chmod(final_path, 0o644)


if __name__ == "__main__":
    main()
