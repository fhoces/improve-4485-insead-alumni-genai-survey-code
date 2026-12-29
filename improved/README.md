# Code for the shares, crosstabs and chi-square tests of Davis and Li (2024), written from the paper

The report is [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/run_all.py`: one command; writes `out/main.txt`, `shares.tsv`, `crosstabs.tsv`, `chisq.tsv` and `choices.tsv`.
- `code/survey.py`: shares, crosstabs and Pearson chi-square statistics.
- `code/questionnaire.py`: reads the questions and answer options from the paper's PDF at run time.
- `code/settings.json`: every open choice as a switch, with its place in the paper.
- `test/`: the tests, a second implementation, the maker of made-up records, the planted errors, `standin_questionnaire.json` (made-up
  questions of the paper's shape, so that the tests run without the PDF), and `printed_page22.tsv` (the paper's
  printed numbers of one crosstab, used only for a diagnostic).
- `inputs/`: no data; `README.txt` gives the layout of the answer records, `SOURCES.tsv` the addresses.
- `log/frozen.txt`: the choices and tests written before any run.
- `out/`: the results of the tests and planted errors. No number there is a result of the study.

The code has never run on the authors' data.
