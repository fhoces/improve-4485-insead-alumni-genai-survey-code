# Improvement of "Early Adoption of Generative AI by Global Business Leaders: Insights from an INSEAD Alumni Survey" (Davis and Li)

arXiv 2404.04543, version 1, working paper of 6 April 2024.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that goes from survey answer records (one row per respondent) to the paper's shares of its 16 questions, its 11
crosstabs and their chi-square tests. The main output is the share of respondents whose organization already used generative AI in the summer
of 2023 (52 percent in the paper). Every choice the paper leaves open is a named switch. Everything is in `improved/`. It holds none of the
authors' materials and no data. **The code has never run on the authors' data**: it has run only on made-up answers, and it reproduces no
number of the paper.

## Where to get the original materials

- **The paper**: https://arxiv.org/abs/2404.04543v1 (PDF: https://arxiv.org/pdf/2404.04543v1). The code reads the questions and answer options
  from this PDF at run time and stops with a message when it is missing. Save it as `improved/inputs/2404.04543v1.pdf`.
- **The survey answers**: not public. They are held by the authors and the school. Access would have to be asked of the authors. The layout
  the code expects is in `improved/inputs/README.txt`.
- The authors published no code.

## Running

Python 3.11 with pypdf (`pip install pypdf`), otherwise the standard library. From `improved/`:

    python3 test/run_tests.py          # tests on hand-made and made-up records, a few seconds; no PDF needed
    python3 test/planted.py            # planted errors, each must make the tests fail
    python3 code/run_all.py inputs                           # with the answer records as inputs/records.csv

The tests need no file of the paper: without the PDF they use `improved/test/standin_questionnaire.json`, a made-up questionnaire
of the same shape. Given the PDF (`python3 test/run_tests.py inputs/2404.04543v1.pdf`), they use the paper's labels and also test the reader.
