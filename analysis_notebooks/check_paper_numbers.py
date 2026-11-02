"""Check every result number in the paper against the value it comes from.

paper_numbers.csv lists, for each number printed in the paper source, where it comes from:

    anchor   the start of the source line that contains it, with every run of digits written as # so that a
             changed number does not move it (each paragraph and table row is one line)
    occurrence  which of the lines with that anchor, counted from 0 (rows of a table can share an anchor)
    index    its position among the numbers of that line, counted from 0
    printed  the number as printed
    source   file:path    a value saved by a notebook, e.g. survey:survey/table2/formal/Delta
             =expression  a value computed from saved values with v("file:path"), e.g. =200 * v("...")
             declared     a declaration of the analysis (a seed, a replicate count, a margin), not a result
             example      an illustrative value (the running example of Table 1, the counterexample of Appendix C)
             label        part of a name, not a quantity (a licence version)
    note     what the number is

A saved or computed value must round (half up) to the printed number at the printed precision; a percentage is
compared with 100 times the value. Usage:  python check_paper_numbers.py <paper>.tex"""
import csv
import json
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKIP_ENV = ("tikzpicture", "CCSXML")
NUM = re.compile(r"(\$-\$|-)?(?<![\w.{\\])(\d{1,3}(?:\{?,\}?\d{3})+|\d+)?(\.\d+)(?!\w|\.\d)|"
                 r"(\$-\$|-)?(?<![\w.{\\])(\d{1,3}(?:\{?,\}?\d{3})+|\d+)(?!\w|\.\d)")
UNIT = re.compile(r"^(pt|cm|mm|em|ex|in|\\columnwidth|\\linewidth|\\textwidth|\\hsize)(?![a-zA-Z])")
COMMANDS = re.compile(r"\\(cite[tp]?|ref|label|eqref|url|href|includegraphics|vspace|hspace|setlength|cline|cmidrule|"
                      r"multicolumn|multirow|resizebox|scalebox|arraystretch|caption\[)\*?(\[[^\]]*\])?(\([^)]*\))?(\{[^}]*\})?")


def numbers_by_line(tex):
    """{line number: [(printed, value, decimals, is_percentage, required)]} for the numbers of the paper body other
    than years. Numbers with decimals, percentages, and whole numbers of 100 or more are required to have a source;
    whole numbers below 100 (indices, tolerances, counts) are checked when the table lists them."""
    lines = tex.split("\n")
    start = next(i for i, l in enumerate(lines) if l.startswith("\\begin{abstract}"))
    out, skip = {}, 0
    for i in range(start, len(lines)):
        line = lines[i]
        if line.startswith("\\end{document}"):
            break
        if "\\bibliography" in line:
            continue
        if any(f"\\begin{{{e}}}" in line for e in SKIP_ENV):
            skip += 1
        if any(f"\\end{{{e}}}" in line for e in SKIP_ENV):
            skip = max(0, skip - 1)
            continue
        if skip or line.lstrip().startswith("%") or line.startswith("\\ccsdesc"):
            continue
        text = re.sub(r"(?<!\\)%.*", "", line)
        masked = COMMANDS.sub(lambda m: " " * len(m.group(0)), text)
        masked = re.sub(r"(\\begin|\\end)\{[^}]*\}(\{[^}]*\})?(\[[^\]]*\])?", lambda m: " " * len(m.group(0)), masked)
        found = []
        for m in NUM.finditer(masked):
            sign = m.group(1) or m.group(4)
            whole, frac = (m.group(2), m.group(3)) if m.group(3) else (m.group(5), None)
            if UNIT.match(masked[m.end():]):
                continue
            pct = masked[m.end():].startswith("\\%") or re.match(r"\s*percent\b", masked[m.end():]) is not None
            required = True
            if frac is None:
                n = int(re.sub(r"\D", "", whole))
                if not pct and 1900 <= n <= 2030 and "," not in whole:
                    continue
                required = pct or n >= 100
            value = Decimal(("-" if sign else "") + (re.sub(r"\D", "", whole) if whole else "0") + (frac or ""))
            found.append((m.group(0), value, len(frac) - 1 if frac else 0, pct, required))
        if found:
            out[i + 1] = found
    return out


def anchor_of(line):
    return re.sub(r"\d+", "#", re.sub(r"\s+", " ", line.strip()))[:70]


_files = {}


def v(ref):
    """The saved value at file:path, e.g. survey:survey/table2/formal/Delta."""
    name, path = ref.split(":", 1)
    if name not in _files:
        _files[name] = json.load(open(HERE / f"results_{name}.json"))
    x = _files[name]
    for key in path.split("/"):
        x = x[int(key)] if isinstance(x, list) else x[key]
    return x


def rounded(x, decimals, percent=False):
    """x rounded half up at the printed precision, computed in decimal arithmetic (100 * 0.2875 is 28.75 exactly)."""
    d = Decimal(repr(float(x))) * (100 if percent else 1)
    return d.quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)


def check(tex_path, table=HERE / "paper_numbers.csv"):
    tex = Path(tex_path).read_text()
    lines = tex.split("\n")
    found = numbers_by_line(tex)
    rows = list(csv.DictReader(open(table)))
    by_anchor = {}
    for ln in found:
        by_anchor.setdefault(anchor_of(lines[ln - 1]), []).append(ln)
    listed, problems, counts = set(), [], {"saved": 0, "computed": 0, "declared": 0, "example": 0, "label": 0}
    for r in rows:
        where = f'"{r["anchor"][:40]}…" #{r["index"]} ({r["printed"]})'
        lns, occ = by_anchor.get(r["anchor"], []), int(r["occurrence"])
        if occ >= len(lns):
            problems.append(f"{where}: line not found")
            continue
        ln, k = lns[occ], int(r["index"])
        listed.add((ln, k))
        if k >= len(found[ln]) or found[ln][k][0] != r["printed"]:
            problems.append(f"{where}: the paper now prints {found[ln][k][0] if k < len(found[ln]) else 'nothing'} here")
            continue
        printed, value, decimals, pct, _ = found[ln][k]
        src = r["source"]
        if src in ("declared", "example", "label"):
            counts[src] += 1
            continue
        x = eval(src[1:], {"v": v}) if src.startswith("=") else v(src)
        counts["computed" if src.startswith("=") else "saved"] += 1
        got = rounded(x, decimals, pct)
        if got != value:
            problems.append(f"{where}: source gives {got} (unrounded {x!r}) [line {ln}]")
    unlisted = [(ln, k, n[0]) for ln, ns in found.items() for k, n in enumerate(ns) if (ln, k) not in listed and n[4]]
    for ln, k, p in unlisted:
        problems.append(f"line {ln} #{k} ({p}): not in the table")
    small = sum(1 for ln, ns in found.items() for k, n in enumerate(ns) if (ln, k) not in listed and not n[4])
    print(f"{len(rows)} numbers listed: {counts['saved']} saved values, {counts['computed']} computed from saved values, "
          f"{counts['declared']} declarations, {counts['example']} illustrative values, {counts['label']} labels; "
          f"{small} whole numbers below 100 not listed (indices, tolerances, and other non-results)")
    print("all agree with the paper" if not problems else f"{len(problems)} problems:")
    for p in problems:
        print("  ", p)
    return not problems


if __name__ == "__main__":
    sys.exit(0 if check(sys.argv[1]) else 1)
