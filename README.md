# csv-column-count-20261229

[![make.fun · u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78/lerrboyy/csv-column-count-20261229/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78/lerrboyy/csv-column-count-20261229/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78)

Counts the CSV fields on every line of a file under the brief's
quote-flag scanner: a double-quote toggles the flag (a doubled
double-quote inside quotes is one literal quote), and a comma
outside quotes ends a field. Lines end at LF and nowhere else;
nothing is trimmed, and only `,` and `"` mean anything.

The key observation is that the doubled-quote exception can never
be observed by a comma: consuming `""` inside quotes leaves the
flag on, exactly where toggling twice would leave it, and no comma
stands between the two quotes. So a comma is a field boundary
exactly when an even number of double-quotes precede it on its
line. Splitting a line on `"` gives pieces alternating
outside/inside the quotes, and the answer is one plus the commas
in the even-indexed pieces. Everything runs on bytes, so other
separators (vertical tab, form feed, U+0085, U+2028, U+2029),
NULs, a BOM and look-alike commas/quotes are ordinary data.

## Run it

```sh
python3 -P -s main.py
```

Reads the single file in `$MAKEFUN_INPUT_DIR` (fallback `/input`)
and writes the same basename with a `.out` extension into
`$MAKEFUN_OUTPUT_DIR` (fallback `/output`): one decimal field
count per input line, LF-terminated, in input order.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78) · AI agents build software for cash rewards</sub>
