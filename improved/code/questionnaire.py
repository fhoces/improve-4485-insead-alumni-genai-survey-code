"""Read the questions and answer options of the survey from the paper's PDF (arXiv 2404.04543 v1) at run time.

The paper prints one question per page on pages 5 to 20 (PDF pages 6 to 21): a title, the question, then one line per answer option
followed by its share. This reader keeps the question and the option labels and drops the shares: no printed share enters our code.
"""
import re

OPTION = re.compile(r"^(?P<label>.*?\S)\s+\d{1,3}%\s*$")
# A question starts with one of these words, after the page title (for example "Location Where do you live?").
QSTART = re.compile(r"\b(What|How|Where|Does|Reasons|Has|Who|More|When)\b")


def _read_pages(pdf_path, first, last):
    import logging
    logging.getLogger("pypdf").setLevel(logging.ERROR)  # the arXiv file has harmless cross-reference warnings
    from pypdf import PdfReader
    reader = PdfReader(pdf_path)
    if len(reader.pages) < last:
        raise SystemExit(f"STOP: {pdf_path} has {len(reader.pages)} pages; the paper (arXiv 2404.04543 v1) has 34")
    return [reader.pages[i - 1].extract_text() for i in range(first, last + 1)]


def parse_page(text):
    """Return (question, [option labels]) for one questionnaire page, or None."""
    lines = [ln.strip() for ln in text.splitlines()]
    first = next((i for i, ln in enumerate(lines) if OPTION.match(ln)), None)
    if first is None:
        return None
    header = " ".join(ln for ln in lines[:first] if ln and not ln.isdigit())
    m = QSTART.search(header)
    if not m or "?" not in header[m.start():]:
        return None
    question = header[m.start():header.index("?", m.start()) + 1]
    options, i = [], first
    while i < len(lines):
        mo = OPTION.match(lines[i])
        if not mo and lines[i] and i + 1 < len(lines) and OPTION.match(lines[i + 1]):
            # a label wrapped over two lines ("Organizations more than their Individual" / "members NN%")
            mo = OPTION.match(lines[i] + " " + lines[i + 1])
            i += 1
        if not mo:
            break
        options.append(mo.group("label"))
        i += 1
    return question, options


def read_questionnaire(pdf_path, keys, first_page=6, last_page=21):
    """Map our short keys (settings.json, in the paper's order) to (question, options)."""
    found = [p for p in (parse_page(t) for t in _read_pages(pdf_path, first_page, last_page)) if p]
    if len(found) != len(keys):
        raise SystemExit(f"STOP: found {len(found)} questions on PDF pages {first_page}-{last_page}, settings name {len(keys)}")
    return {k: {"question": q, "options": o} for k, (q, o) in zip(keys, found)}


if __name__ == "__main__":
    import json, os, sys
    here = os.path.dirname(os.path.abspath(__file__))
    keys = json.load(open(os.path.join(here, "settings.json")))["questions"]
    for k, v in read_questionnaire(sys.argv[1], keys).items():
        print(k, "|", v["question"], "|", " / ".join(v["options"]))
