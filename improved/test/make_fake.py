"""Write made-up answer records in the layout code/run_all.py reads. They mean nothing about the real survey.

    python3 test/make_fake.py <paper pdf, or test/standin_questionnaire.json> <out csv> [--seed N] [--rows N]

Labels come from the paper's PDF through code/questionnaire.py. Answer shares are drawn at random from the seed (never the paper's
printed shares). Organization use is made to fall with age so that a swap of age labels changes the crosstab. Blanks: the three
demographic questions are left blank together for a random share of rows (the paper's counts for them are equal), industry and
organization size a little more often; a few cells hold texts that are not an option ("Don't know", "n/a", "-").
"""
import argparse, csv, json, math, os, random, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "code"))
import questionnaire  # noqa: E402

UNUSABLE = ["Don't know", "n/a", "-"]


def dirichlet(rng, k, alpha=3.0):
    g = [rng.gammavariate(alpha, 1.0) for _ in range(k)]
    return [x / sum(g) for x in g]


def pick(rng, opts, probs):
    return rng.choices(opts, weights=probs, k=1)[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("out")
    ap.add_argument("--seed", type=int, default=4485)
    ap.add_argument("--rows", type=int, default=1207)  # usable responses, page 4
    a = ap.parse_args()
    settings = json.load(open(os.path.join(ROOT, "code", "settings.json")))
    if a.pdf.endswith(".json"):
        sq = json.load(open(a.pdf))
        qn = {k: sq[k] for k in settings["questions"]}
    else:
        qn = questionnaire.read_questionnaire(a.pdf, settings["questions"])
    rng = random.Random(a.seed)
    multi, sep = settings["multi_select"], settings["multi_separator"]
    probs = {k: (None if k in multi else dirichlet(rng, len(v["options"]))) for k, v in qn.items()}
    pmulti = {k: [rng.uniform(0.1, 0.9) for _ in qn[k]["options"]] for k in multi}
    c0, slope = rng.uniform(0.8, 1.6), rng.uniform(0.35, 0.55)  # organization use falls with the age group index (logistic)
    p_demo_blank, p_blank, p_unusable = rng.uniform(0.08, 0.18), rng.uniform(0.01, 0.04), rng.uniform(0.005, 0.015)
    rows = []
    for i in range(a.rows):
        r = {"respondent_id": f"R{i + 1:05d}", "submitted": f"2023-{7 + (i * 2) // a.rows:02d}-{1 + (i * 31 // a.rows) % 28:02d}"}
        for k in settings["questions"]:
            opts = qn[k]["options"]
            if k in multi:
                chosen = [o for o, p in zip(opts, pmulti[k]) if rng.random() < p]
                r[k] = sep.join(chosen) if chosen else ""
            elif k == "org_genai" and r.get("age"):
                ai = qn["age"]["options"].index(r["age"])
                p_use = 1 / (1 + math.exp(-(c0 - slope * ai)))
                rest = sum(probs[k][1:])
                r[k] = pick(rng, opts, [p_use] + [(1 - p_use) * p / rest for p in probs[k][1:]])
            else:
                r[k] = pick(rng, opts, probs[k])
        if rng.random() < p_demo_blank:
            for k in settings["demographics"]:
                r[k] = ""
        for k in ("industry", "org_size"):
            if rng.random() < p_blank:
                r[k] = ""
        for k in settings["questions"]:
            u = rng.random()
            if u < p_blank / 2:
                r[k] = ""
            elif u < p_blank / 2 + p_unusable and k not in multi:
                r[k] = rng.choice(UNUSABLE)
        rows.append(r)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["respondent_id", "submitted"] + settings["questions"])
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} made-up rows to {a.out}")


if __name__ == "__main__":
    main()
