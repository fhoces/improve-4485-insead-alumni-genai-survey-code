"""Plant errors one at a time in a temporary copy of code/ and check that the tests T1 and T2 fail on each.

    python3 test/planted.py [<paper pdf>] [--out <file>]   (without the PDF the tests use the made-up stand-in questionnaire)
"""
import argparse, os, shutil, subprocess, sys, tempfile

TEST = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(os.path.dirname(TEST), "code")

PLANTS = [
    ("a: share taken over all 62,870 alumni invited instead of respondents", "survey.py",
     "return {o: counts[o] / base for o in opts}, base", "return {o: counts[o] / 62870 for o in opts}, base"),
    ("b: an unusable answer (\"Don't know\" or other text) counted as the first option, Already using", "survey.py",
     "return cell if cell in options else None", "return cell if cell in options else options[0]"),
    ("c: two age group labels swapped in the crosstab (the second and third: 21-30 and 31-40 in the paper)", "survey.py",
     "    return counts, shares, base",
     "    shares[gopts[1]], shares[gopts[2]] = shares[gopts[2]], shares[gopts[1]]\n    return counts, shares, base"),
    ("d: blank answers kept in the base of a share under the default switch", "survey.py",
     'if base_switch == "all_rows":', "if True:"),
    ("e: the second option ('Will use soon, in the next year' for the main question) counted as the first ('Already using')", "survey.py",
     "return cell if cell in options else None",
     'return (options[0] if cell == options[1] else cell) if cell in options else None'),
    ("f: crosstab base leaves out group members with no usable answer under the default switch", "survey.py",
     'if sw["crosstab_base"] == "all_in_group":', "if False:"),
    ("g: degrees of freedom count every printed group and answer option, also empty ones (added by the second check)", "survey.py",
     "return stat, (len(groups) - 1) * (len(answers) - 1)",
     "return stat, (len(counts) - 1) * (len(next(iter(counts.values()))) - 1)"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf", nargs="?", default="")
    ap.add_argument("--out")
    a = ap.parse_args()
    lines, ok_all = [], True
    for name, fname, old, new in PLANTS:
        with tempfile.TemporaryDirectory() as tmp:
            code = os.path.join(tmp, "code")
            shutil.copytree(CODE, code, ignore=shutil.ignore_patterns("__pycache__"))
            src = open(os.path.join(code, fname)).read()
            if src.count(old) != 1:
                lines.append(f"NOT PLANTED\t{name}\t(text found {src.count(old)} times)")
                ok_all = False
                continue
            open(os.path.join(code, fname), "w").write(src.replace(old, new))
            r = subprocess.run([sys.executable, "-I", os.path.join(TEST, "run_tests.py"), *([os.path.abspath(a.pdf)] if a.pdf else []),
                                "--code", code, "--only", "T1,T2"], capture_output=True, text=True)
            failed = [l.split("\t")[1] for l in r.stdout.splitlines() if l.startswith("FAILED")]
            caught = r.returncode == 1 and failed
            r2 = subprocess.run([sys.executable, "-I", os.path.join(TEST, "run_tests.py"), *([os.path.abspath(a.pdf)] if a.pdf else []),
                                 "--code", code, "--only", "T2"], capture_output=True, text=True)
            t2 = "T2 alone also fails" if r2.returncode == 1 else "T2 alone passes"
            ok_all &= bool(caught)
            lines.append(f"{'caught' if caught else 'MISSED'}\t{name}\t{len(failed)} checks failed, first: "
                         f"{failed[0] if failed else (r.stderr.strip().splitlines() or ['none'])[-1]}; {t2}")
    print("\n".join(lines))
    if a.out:
        open(a.out, "w").write("\n".join(lines) + "\n")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
