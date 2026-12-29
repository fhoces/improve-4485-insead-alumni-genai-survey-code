"""A second implementation, written apart from code/survey.py, of the default switches: every share, crosstab cell and chi-square.

Standard library only. It does not import code/survey.py; it takes the option labels as an argument.
"""
import csv
from collections import Counter, defaultdict


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def answers(cell, labels, multi):
    """Set of valid labels in a cell (empty set = no usable answer)."""
    if multi:
        parts = {p.strip() for p in (cell or "").split("|")}
        return {l for l in labels if l in parts}
    c = (cell or "").strip()
    return {c} if c in labels else set()


def shares(rows, key, labels, multi):
    sel = [answers(r[key], labels, multi) for r in rows]
    used = [s for s in sel if s]
    c = Counter(l for s in used for l in s)
    return {l: c[l] / len(used) for l in labels} if used else {}


def table(rows, ans, ans_labels, ans_multi, grp, grp_labels):
    cnt, n = defaultdict(Counter), Counter()
    for r in rows:
        g = (r[grp] or "").strip()
        if g not in grp_labels:
            continue
        n[g] += 1  # the base of a group: its members, with a usable answer or not (default crosstab_base)
        for l in answers(r[ans], ans_labels, ans_multi):
            cnt[g][l] += 1
    return cnt, n


def chi2(cnt, grp_labels, ans_labels):
    gs = [g for g in grp_labels if sum(cnt[g].values())]
    as_ = [a for a in ans_labels if sum(cnt[g][a] for g in gs)]
    mat = [[cnt[g][a] for a in as_] for g in gs]
    rt = [sum(row) for row in mat]
    ct = [sum(col) for col in zip(*mat)]
    tot = sum(rt)
    s = sum((mat[i][j] - rt[i] * ct[j] / tot) ** 2 / (rt[i] * ct[j] / tot) for i in range(len(gs)) for j in range(len(as_)))
    return s, (len(gs) - 1) * (len(as_) - 1)
