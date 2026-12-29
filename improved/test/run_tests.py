"""Tests of the chain. Printed numbers of the paper live in test/ only (printed_page22.tsv and the targets below).

    python3 test/run_tests.py [<paper pdf>] [--code <code folder>] [--checks <file>] [--only T1,T2]

Without the paper's PDF, T1 and T2 run on test/standin_questionnaire.json (made-up labels of the same shape) and T3 is skipped.

T1 hand-made records with shares worked out by hand; T2 the code against test/independent.py on made-up records (written by
test/make_fake.py to a temporary folder); T3 the questionnaire reader; T4 a diagnostic on printed values (page 22), never a test of
the level. Exit 1 when T1, T2 or T3 fails.
"""
import argparse, csv, importlib, json, math, os, subprocess, sys, tempfile
from decimal import Decimal, ROUND_HALF_UP

TEST = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TEST)
import independent  # noqa: E402

PRINTED_MAIN = 52          # page 16 and abstract: "Already using", whole percent
PRINTED_CHI2_AGE_ORG = (55.417, 21)  # page 23, chi-square of organization use by age
OPTION_COUNTS = [4, 4, 12, 8, 6, 6, 3, 6, 6, 6, 3, 4, 3, 3, 3, 6]


def load(code_dir):
    for m in ("survey", "questionnaire", "run_all"):
        sys.modules.pop(m, None)
    sys.path.insert(0, code_dir)
    mods = [importlib.import_module(m) for m in ("survey", "questionnaire", "run_all")]
    sys.path.remove(code_dir)
    return mods


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol


def t1(run_all, pdf, tmp, qn, standin):
    """Twelve hand-made rows. Expected values worked out by hand in the comments."""
    settings = json.load(open(os.path.join(os.path.dirname(run_all.__file__), "settings.json")))
    U, S, L, N = qn["org_genai"]["options"]
    P, W, Y = qn["genai_where"]["options"]
    A2, A3, A4 = qn["age"]["options"][1:4]  # 21-30, 31-40, 41-50 in the paper
    data = [  # age, org_genai, genai_where
        (A2, U, f"{P} | {W}"), (A2, U, W), (A2, N, Y),
        (A3, U, P), (A3, S, ""), (A3, S, P), (A3, N, Y),
        ("", U, W),
        (A4, "Don't know", P), (A4, "", ""), (A4, U, f"{W} | {P}"), (A4, U, Y),
    ]
    path = os.path.join(tmp, "t1.csv")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["respondent_id"] + settings["questions"])
        w.writeheader()
        for i, (age, org, where) in enumerate(data):
            r = {k: "" for k in settings["questions"]}
            r.update(respondent_id=f"T{i}", age=age, org_genai=org, genai_where=where)
            w.writerow(r)
    inputs = tmp if standin else os.path.dirname(pdf)
    sqn = qn if standin else None
    res = run_all.run(inputs, path, qn=sqn)
    out = []
    org, base = res["shares"]["org_genai"]
    out.append(("T1 main share over answered (6 of 10)", org[U], 0.6))
    out.append(("T1 main base (10 usable answers)", base, 10))
    out.append(("T1 will use soon (2 of 10)", org[S], 0.2))
    where, wbase = res["shares"]["genai_where"]
    out.append(("T1 personal life (5 of 10)", where[P], 0.5))
    out.append(("T1 at work (4 of 10)", where[W], 0.4))
    ct = next(c for c in res["crosstabs"] if c["answer"] == "org_genai" and c["group"] == "age")
    out.append(("T1 crosstab 21-30 already (2 of 3)", ct["shares"][A2][U], 2 / 3))
    out.append(("T1 crosstab 31-40 already (1 of 4)", ct["shares"][A3][U], 0.25))
    out.append(("T1 crosstab 41-50 already (2 of 4, blank and Don't know in base)", ct["shares"][A4][U], 0.5))
    out.append(("T1 crosstab 31-40 soon (2 of 4)", ct["shares"][A3][S], 0.5))
    # Added by the second check: the chi-square of organization use by age on these rows, where five age groups and the
    # answer "Will use later" are empty. Usable counts by hand (already, soon, no plans): 21-30 (2, 0, 1), 31-40 (1, 2, 1),
    # 41-50 (2, 0, 0); the row with no age is out. Empty groups and answers are dropped: a 3 by 3 table, 4 degrees of freedom.
    hand = [[2, 0, 1], [1, 2, 1], [2, 0, 0]]
    rt, cs, tot = [sum(r) for r in hand], [sum(c) for c in zip(*hand)], sum(map(sum, hand))
    hand_chi = sum((hand[i][j] - rt[i] * cs[j] / tot) ** 2 / (rt[i] * cs[j] / tot) for i in range(3) for j in range(3))
    out.append(("T1 chi-square of organization use by age, empty groups and answers dropped", ct["chi2"], hand_chi))
    out.append(("T1 degrees of freedom of organization use by age (3 groups by 3 answers)", ct["df"], 4))
    alt = run_all.run(inputs, path, sets=["denominator=all_rows"], qn=sqn)
    out.append(("T1 switch denominator=all_rows (6 of 12)", alt["shares"]["org_genai"][0][U], 0.5))
    sv = importlib.import_module("survey")
    stat, df = sv.chi_square({"g1": {"x": 10, "y": 20}, "g2": {"x": 30, "y": 40}})
    out.append(("T1 chi-square of a 2 by 2 table, 100*(400-600)^2/(30*70*40*60)", stat, 100 * 200 ** 2 / (30 * 70 * 40 * 60)))
    out.append(("T1 degrees of freedom 2 by 2", df, 1))
    return [(n, a, b, close(a, b)) for n, a, b in out]


def t2(run_all, pdf, tmp, standin, seed=4485):
    fake = os.path.join(tmp, "fake.csv")
    src = os.path.join(TEST, "standin_questionnaire.json") if standin else pdf
    subprocess.run([sys.executable, "-I", os.path.join(TEST, "make_fake.py"), src, fake, "--seed", str(seed)],
                   check=True, capture_output=True)
    settings = json.load(open(os.path.join(os.path.dirname(run_all.__file__), "settings.json")))
    sq = json.load(open(src)) if standin else None
    res = run_all.run(tmp if standin else os.path.dirname(pdf), fake,
                      qn={k: sq[k] for k in settings["questions"]} if standin else None)
    rows, qn, multi = independent.read(fake), res["qn"], settings["multi_select"]
    worst, n = 0.0, 0
    for k in settings["questions"]:
        ind = independent.shares(rows, k, qn[k]["options"], k in multi)
        for o in qn[k]["options"]:
            worst, n = max(worst, abs(ind[o] - res["shares"][k][0][o])), n + 1
    out = [("T2 every share of pages 5-20 (" + f"{n} cells), largest gap", worst, 0.0)]
    worst_ct, worst_chi, n = 0.0, 0.0, 0
    for ct in res["crosstabs"]:
        a, g = ct["answer"], ct["group"]
        cnt, base = independent.table(rows, a, qn[a]["options"], a in multi, g, qn[g]["options"])
        for go in qn[g]["options"]:
            for ao in qn[a]["options"]:
                mine = cnt[go][ao] / base[go] if base[go] else float("nan")
                theirs = ct["shares"][go][ao]
                if not (math.isnan(mine) and math.isnan(theirs)):
                    worst_ct, n = max(worst_ct, abs(mine - theirs)), n + 1
        s, df = independent.chi2(cnt, qn[g]["options"], qn[a]["options"])
        worst_chi = max(worst_chi, abs(s - ct["chi2"]) + abs(df - ct["df"]))
    out.append((f"T2 every crosstab cell ({n} cells), largest gap", worst_ct, 0.0))
    out.append(("T2 every chi-square and df (11 tables), largest gap", worst_chi, 0.0))
    # the made-up records must let a swap of age labels show: organization use differs between neighbouring age groups
    ct = next(c for c in res["crosstabs"] if c["answer"] == "org_genai" and c["group"] == "age")
    ages = qn["age"]["options"]
    gap = min(abs(ct["shares"][ages[i]][qn["org_genai"]["options"][0]] - ct["shares"][ages[i + 1]][qn["org_genai"]["options"][0]])
              for i in range(1, 6))
    res_ = [(nm, a, b, close(a, b)) for nm, a, b in out]
    res_.append(("T2 made-up records: smallest gap in organization use between neighbouring age groups 21-30 to 71-80",
                 "above 0.01" if gap > 0.01 else "0.01 or less", "above 0.01", gap > 0.01))
    return res_


def t3(questionnaire, pdf):
    settings = json.load(open(os.path.join(os.path.dirname(questionnaire.__file__), "settings.json")))
    qn = questionnaire.read_questionnaire(pdf, settings["questions"])
    counts = [len(qn[k]["options"]) for k in settings["questions"]]
    return [("T3 option counts of the 16 questions", str(counts), str(OPTION_COUNTS), counts == OPTION_COUNTS),
            ("T3 first option of the main question", qn["org_genai"]["options"][0], "Already using",
             qn["org_genai"]["options"][0] == "Already using")]


def half_up(x, places):
    return float(Decimal(repr(x)).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))


def admissible(pcts, nmax=1000):
    """Every n with whole k such that each printed one-decimal share is 100k/n rounded half up, and sum k <= n."""
    found = []
    for n in range(1, nmax + 1):
        ks = []
        for p in pcts:
            k0 = round(p * n / 100)
            k = next((k for k in (k0 - 1, k0, k0 + 1) if k >= 0 and half_up(100 * k / n, 1) == p), None)
            if k is None:
                break
            ks.append(k)
        else:
            if sum(ks) <= n:
                found.append((n, ks))
    return found


def t4(survey):
    rows = list(csv.DictReader(open(os.path.join(TEST, "printed_page22.tsv")), delimiter="\t"))
    opts = list(rows[0].keys())[1:5]
    lines = []
    for label, choose in (("smallest admissible n", lambda c, r: c[0]),
                          ("n nearest to the page 8 age share times 1,046",
                           lambda c, r: min(c, key=lambda x: abs(x[0] - float(r["age_share_page8"]) * 10.46)))):
        counts, tot_n, tot_ans, tot_u = {}, 0, 0, 0
        for r in rows:
            c = admissible([float(r[o]) for o in opts])
            n, ks = choose(c, r)
            counts[r["age"]] = dict(zip(opts, ks))
            tot_n, tot_ans, tot_u = tot_n + n, tot_ans + sum(ks), tot_u + ks[0]
        stat, df = survey.chi_square(counts)
        # only the comparison is written (no count or share that the authors did not print)
        sh = 100 * tot_u / tot_ans
        ok = round(sh) == PRINTED_MAIN and abs(sh - PRINTED_MAIN) <= 0.04 * PRINTED_MAIN
        okc = abs(stat - PRINTED_CHI2_AGE_ORG[0]) <= 0.04 * PRINTED_CHI2_AGE_ORG[0] and df == PRINTED_CHI2_AGE_ORG[1]
        lines.append(f"diagnostic\tT4 ({label}): pooled share already using over usable answers rounds to the printed "
                     f"{PRINTED_MAIN} and is within 4 percent: {'yes' if ok else 'no'}; chi-square {stat:.3f} with {df} df "
                     f"against the printed {PRINTED_CHI2_AGE_ORG[0]} with {PRINTED_CHI2_AGE_ORG[1]}: "
                     f"{'within 4 percent' if okc else 'outside 4 percent'}")
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf", nargs="?", default="")
    ap.add_argument("--code", default=os.path.join(os.path.dirname(TEST), "code"))
    ap.add_argument("--checks")
    ap.add_argument("--only", default="T1,T2,T3,T4")
    a = ap.parse_args()
    survey, questionnaire, run_all = load(os.path.abspath(a.code))
    only = a.only.split(",")
    results, notes = [], []
    pdf = os.path.abspath(a.pdf) if a.pdf else ""
    standin = not (pdf and os.path.exists(pdf))
    keys = json.load(open(os.path.join(os.path.abspath(a.code), "settings.json")))["questions"]
    if standin:
        sq = json.load(open(os.path.join(TEST, "standin_questionnaire.json")))
        qn = {k: sq[k] for k in keys}
    else:
        qn = questionnaire.read_questionnaire(pdf, keys)
    with tempfile.TemporaryDirectory() as tmp:
        if "T1" in only:
            results += t1(run_all, pdf, tmp, qn, standin)
        if "T2" in only:
            results += t2(run_all, pdf, tmp, standin)
    if "T3" in only and standin:
        notes.append("skipped\tT3 the questionnaire reader: no paper PDF given; T1 and T2 ran on the made-up stand-in questionnaire")
    elif "T3" in only:
        results += t3(questionnaire, pdf)
    if "T4" in only:
        notes += t4(survey)
    text = [f"{'passed' if ok else 'FAILED'}\t{n}\tours {x}\texpected {y}" for n, x, y, ok in results] + notes
    print("\n".join(text))
    if a.checks:
        open(a.checks, "w").write("\n".join(text) + "\n")
    sys.exit(0 if all(r[3] for r in results) else 1)


if __name__ == "__main__":
    main()
