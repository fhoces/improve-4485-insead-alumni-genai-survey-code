"""One command for the whole chain: answer records of the INSEAD alumni survey to the paper's shares, crosstabs and chi-square tests.

    python3 code/run_all.py <inputs folder> [--records <file>] [--out <folder>] [--set name=value ...]

<inputs folder> holds the paper, 2404.04543v1.pdf (https://arxiv.org/pdf/2404.04543v1), and, unless --records names another file,
records.csv: the answer records (one row per respondent; layout in README). The records are not public. test/make_fake.py writes
made-up records of the same layout. Outputs: main.txt, shares.tsv, crosstabs.tsv, chisq.tsv, choices.tsv in --out (default out/).
Exit code 0 on success, 2 when an input stopped the run.
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import questionnaire, survey  # noqa: E402


def run(inputs, records=None, out=None, sets=(), qn=None):
    """qn: a questionnaire already read (the tests' stand-in); by default it is read from the paper's PDF."""
    settings = json.load(open(os.path.join(HERE, "settings.json")))
    sw = dict(settings["switches"])
    for s in sets:
        k, _, v = s.partition("=")
        if k not in sw:
            raise SystemExit(f"STOP: no switch named {k}")
        sw[k] = v
    pdf = os.path.join(inputs, "2404.04543v1.pdf")
    records = records or os.path.join(inputs, "records.csv")
    for p in ((records,) if qn is not None else (pdf, records)):
        if not os.path.exists(p):
            raise SystemExit(f"STOP: missing input {p}")
    if qn is None:
        qn = questionnaire.read_questionnaire(pdf, settings["questions"])
    rows = survey.keep_rows(survey.load_records(records, settings["questions"]), qn, settings, sw)

    res = {"switches": sw, "rows": len(rows), "shares": {}, "crosstabs": [], "qn": qn}
    for k in settings["questions"]:
        res["shares"][k] = survey.marginal(rows, k, qn, settings, sw)
    for ct in settings["crosstabs"]:
        counts, shares, base = survey.crosstab(rows, ct["answer"], ct["group"], qn, settings, sw)
        stat, df = survey.chi_square(counts)
        res["crosstabs"].append(dict(ct, counts=counts, shares=shares, base=base, chi2=stat, df=df))
    m = settings["main"]
    label = qn[m["question"]]["options"][m["option_index"]]
    res["main"] = (label, res["shares"][m["question"]][0][label], res["shares"][m["question"]][1])

    if out:
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "main.txt"), "w") as f:
            f.write(f"question: {qn[m['question']]['question']}\noption: {label}\n"
                    f"share: {survey.pct(res['main'][1], 0)} percent (unrounded {res['main'][1]:.6f}), base {res['main'][2]:g}\n"
                    f"rows kept: {len(rows)}\nswitches: {json.dumps(sw)}\n")
        with open(os.path.join(out, "shares.tsv"), "w") as f:
            f.write("question\toption\tshare_pct\tunrounded\tbase\n")
            for k in settings["questions"]:
                sh, base = res["shares"][k]
                for o in qn[k]["options"]:
                    f.write(f"{k}\t{o}\t{survey.pct(sh[o], 0)}\t{sh[o]:.6f}\t{base:g}\n")
        with open(os.path.join(out, "crosstabs.tsv"), "w") as f:
            f.write("answer\tgroup\tgroup_option\tanswer_option\tshare_pct\tcount\tgroup_base\n")
            for ct in res["crosstabs"]:
                for g in qn[ct["group"]]["options"]:
                    for a in qn[ct["answer"]]["options"]:
                        f.write(f"{ct['answer']}\t{ct['group']}\t{g}\t{a}\t{survey.pct(ct['shares'][g][a], 1)}\t"
                                f"{ct['counts'][g][a]:g}\t{ct['base'][g]:g}\n")
        with open(os.path.join(out, "chisq.tsv"), "w") as f:
            f.write("answer\tgroup\tchi2\tdf\tplace\n")
            for ct in res["crosstabs"]:
                f.write(f"{ct['answer']}\t{ct['group']}\t{ct['chi2']:.3f}\t{ct['df']}\t{ct['place']}\n")
        with open(os.path.join(out, "choices.tsv"), "w") as f:
            f.write("choice\tvalue used\tplace in the paper\n")
            for k, v in sw.items():
                f.write(f"switch {k}\t{v}\t{settings['places'][k]}\n")
            for k, why in settings["multi_select"].items():
                f.write(f"multi-select {k}\tyes\t{why}\n")
            f.write("record layout\tone row per respondent; option labels as printed; multi-select joined by ' | '\t"
                    "not described in the paper\n")
            f.write("chi-square of a multi-select answer\ton selection counts\tpage 22: 14 degrees of freedom for age by domain\n")
            f.write("empty group or answer in a chi-square\tdropped, degrees of freedom follow\tnot stated\n")
            f.write("rounding\twhole percents for pages 5-20, one decimal for crosstabs, half up\tas printed\n")
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs")
    ap.add_argument("--records")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(HERE), "out"))
    ap.add_argument("--set", action="append", default=[])
    a = ap.parse_args()
    r = run(a.inputs, a.records, a.out, a.set)
    print(f"{r['main'][0]}: {survey.pct(r['main'][1], 0)} percent of {r['main'][2]:g} (rows kept {r['rows']}); outputs in {a.out}")
