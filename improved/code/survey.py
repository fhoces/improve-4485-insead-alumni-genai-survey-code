"""Shares, crosstabs and chi-square statistics of the INSEAD alumni survey, from one row per respondent.

Records: a CSV file, one row per respondent, one column per question key of settings.json. A single-choice cell holds the option label
as printed in the paper; a multi-select cell holds the chosen labels joined by the separator of settings.json; an empty cell is no answer.
"""
import csv
from decimal import Decimal, ROUND_HALF_UP


def load_records(path, keys):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    missing = [k for k in keys if rows and k not in rows[0]]
    if not rows or missing:
        raise SystemExit(f"STOP: {path} has no rows or lacks the columns {missing}")
    return rows


def clean(cell, options, multi, sep):
    """The usable answer of one cell: a label (single choice), a tuple of labels (multi-select), or None (blank or unusable)."""
    cell = (cell or "").strip()
    if not cell:
        return None
    if multi:
        chosen = tuple(o for o in options if o in [t.strip() for t in cell.split(sep.strip())])
        return chosen or None
    return cell if cell in options else None


def weight_of(row, sw):
    if sw["weights"] == "none":
        return 1.0
    w = row.get(sw["weights"], "")
    if w == "":
        raise SystemExit(f"STOP: weight column {sw['weights']} missing or blank")
    return float(w)


def keep_rows(rows, qn, settings, sw):
    """Rows that stay in the analysis under the switch 'unusable'."""
    if sw["unusable"] == "blank_or_unknown":
        return rows
    if sw["unusable"] == "require_demographics":
        sep = settings["multi_separator"]
        return [r for r in rows if all(clean(r[k], qn[k]["options"], False, sep) for k in settings["demographics"])]
    raise SystemExit(f"STOP: unknown value of unusable: {sw['unusable']}")


def marginal(rows, key, qn, settings, sw):
    """Share of each option of one question. Returns (dict option -> share, base)."""
    opts, multi, sep = qn[key]["options"], key in settings["multi_select"], settings["multi_separator"]
    base_switch = sw["multi_base"] if multi else sw["denominator"]
    counts = {o: 0.0 for o in opts}
    base = 0.0
    for r in rows:
        a, w = clean(r[key], opts, multi, sep), weight_of(r, sw)
        if a is None:
            if base_switch == "all_rows":
                base += w
            continue
        base += w
        for o in (a if multi else (a,)):
            counts[o] += w
    if base == 0:
        return {o: float("nan") for o in opts}, 0.0
    return {o: counts[o] / base for o in opts}, base


def crosstab(rows, answer, group, qn, settings, sw):
    """Counts and shares of each answer option within each group option (the layout of the paper's crosstabs)."""
    sep = settings["multi_separator"]
    aopts, gopts = qn[answer]["options"], qn[group]["options"]
    amulti, gmulti = answer in settings["multi_select"], group in settings["multi_select"]
    if gmulti:
        raise SystemExit(f"STOP: grouping by a multi-select question ({group}) is not defined")
    if sw["crosstab_base"] not in ("all_in_group", "answered"):
        raise SystemExit(f"STOP: unknown value of crosstab_base: {sw['crosstab_base']}")
    counts = {g: {a: 0.0 for a in aopts} for g in gopts}
    base = {g: 0.0 for g in gopts}
    for r in rows:
        g = clean(r[group], gopts, False, sep)
        if g is None:
            continue
        a, w = clean(r[answer], aopts, amulti, sep), weight_of(r, sw)
        if a is None:
            if sw["crosstab_base"] == "all_in_group":
                base[g] += w
            continue
        base[g] += w
        for o in (a if amulti else (a,)):
            counts[g][o] += w
    shares = {g: {a: (counts[g][a] / base[g] if base[g] else float("nan")) for a in aopts} for g in gopts}
    return counts, shares, base


def chi_square(counts):
    """Pearson chi-square of a table {group: {answer: count}}; empty rows and columns are dropped. Returns (statistic, df)."""
    groups = [g for g in counts if sum(counts[g].values()) > 0]
    answers = [a for a in next(iter(counts.values())) if sum(counts[g][a] for g in groups) > 0]
    n = sum(counts[g][a] for g in groups for a in answers)
    gt = {g: sum(counts[g][a] for a in answers) for g in groups}
    at = {a: sum(counts[g][a] for g in groups) for a in answers}
    stat = 0.0
    for g in groups:
        for a in answers:
            e = gt[g] * at[a] / n
            stat += (counts[g][a] - e) ** 2 / e
    return stat, (len(groups) - 1) * (len(answers) - 1)


def pct(x, places):
    """A share as a percent, rounded half up as printed (0 places for pages 5-20, 1 for the crosstabs)."""
    if x != x:
        return "NA"
    q = Decimal(1).scaleb(-places)
    return str((Decimal(repr(x)) * 100).quantize(q, rounding=ROUND_HALF_UP))
