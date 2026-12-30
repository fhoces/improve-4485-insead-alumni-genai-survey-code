# Improvement report: Early adoption of generative AI, INSEAD alumni survey

| | |
|---|---|
| Study | Early Adoption of Generative AI by Global Business Leaders: Insights from an INSEAD Alumni Survey |
| Authors | Jason P. Davis and Jian Bai Li, 2024 |
| Version used | arXiv version 1, working paper of 6 April 2024, https://arxiv.org/abs/2404.04543v1 |
| Census score before | 2 of 6: method described in detail (a survey of the alumni of a business school, with its dates, its questions and its answer options printed, and shares of the answers); no code or data published |
| Census score after | 3 of 6: code written from the paper, from answer records of the shape the questionnaire describes to the paper's shares, crosstabs and chi-square tests; tested on made-up answers, because the answers are private; mark "our code, never run on the authors' data" |
| Date | 29 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 6.09 dollars at API list prices: 2.97 for the searches, the code and its checks and 3.12 for the second check and this repository |

## 1. Summary
The authors published no code and no data, so the main result (52 percent of respondents' organizations already used generative AI in the summer of 2023) could not be recomputed. This repository adds code that goes from one row per respondent to every share of the paper's 16 questions, to its 11 crosstabs and to their chi-square tests, with each choice the paper leaves open as a named switch. The new score means the computation is written down and tested, but it has never run on the real answers, which only the authors and the school hold.

## 2. What the authors published
The paper only: the questions, their answer options and the shares of the answers (pages 5 to 20), crosstabs by age, industry and region with chi-square tests (pages 21 to 29). No code, no answer file, no data statement.
Searched on 29 December 2026: DataCite (title, authors and DOI), GitHub (two searches), the arXiv record (one version, no journal reference), OpenAlex and Crossref (only an SSRN posting of the same paper), Zenodo. Nothing found. The census score of 25 December 2026 had searched the arXiv page, the authors' and school's pages, OSF, Harvard Dataverse, Hugging Face and the web; the school's pages could not be read by automated access.

## 3. What was improved
`code/` reads the questions and answer options from the paper's PDF at run time and keeps only the labels; the printed shares never enter the code. From answer records with one row per respondent it computes the share of each option of the 16 questions, the 11 crosstabs (share of each answer within each age group, industry or region) and their Pearson chi-square statistics with degrees of freedom. One command runs it all: `python3 code/run_all.py <inputs folder>`.
`code/settings.json` holds every open choice as a switch, each with its place in the paper (section 6).
`test/` holds the tests, a generator of made-up records, a second implementation written apart from the main code, and the planted errors. The paper's printed numbers live in `test/` only.

## 4. How it was checked
All checks were run by the builder on 29 December 2026, and again from a clean copy with the same results (`out/checks.txt`, `out/planted.txt`).
- Twelve hand-made records with shares worked out by hand: 14 of 14 checks passed (main share, base, a multi-select question, crosstab cells, one switch, a chi-square of a 2 by 2 table, and the chi-square and degrees of freedom of a crosstab with empty groups).
- Made-up records (1,207 rows, with blanks and unusable texts) against a second implementation: every share (83 cells), every crosstab cell (386) and every chi-square (11 tables) equal.
- The reader of the questionnaire finds the 16 questions and the right number of options for each. The other tests also run without the paper, on a made-up stand-in questionnaire of the same shape; all of them pass and every planted error is caught in both forms.
- Seven planted errors, each in a copy of the code, all made the tests fail. The first six also fail the made-up records test on its own: the share taken over all 62,870 alumni instead of respondents; an unusable answer counted as "Already using"; two age group labels swapped in a crosstab; blank answers kept in the base; "Will use soon, in the next year" counted as already using; the crosstab base cut to usable answers. The seventh, added by the second check, counts empty groups in the degrees of freedom; only the hand-made records catch it, since the made-up records leave no group empty.
- A diagnostic on printed numbers only (not a test of the level): from the printed crosstab of organization use by age (page 22), the size of each age group was recovered from its one-decimal shares by two rules fixed in advance. Pooled over age groups, the share already using rounds to the printed 52 percent under both rules. Our chi-square on the recovered counts gives the printed 55.417 with 21 degrees of freedom under the second rule (group sizes nearest the printed age shares), and 55.021 under the first (smallest sizes that fit). This checks our crosstab layout and test statistic against the paper. It adds nothing to the level, since it is arithmetic on printed numbers.
Second check, 29 December 2026, by a new agent that had not built the code: its own program, written from the paper and the frozen note before it opened this code, gave on the made-up records the same main share, the same crosstab of organization use by age (both bases) and the same chi-square statistics and degrees of freedom. A run from a clean copy gave identical outputs. Six further planted errors of the checker's own (multi-select shares over selections, expected counts from one margin only, respondents with no age left out of the shares but kept in the base, a wrong default filter, a wrong chi-square layout, multi-select counts cut to one per respondent) all made the tests fail. One more (empty groups counted in the degrees of freedom) passed at first, so a check was added (see above). No number of the code changed.

## 5. What it does not do
It has never run on the authors' answers, so it reproduces no number of the paper. The made-up records mean nothing about the survey, and their shares are not reported. The layout of the records is ours. The real export may differ, and then a small conversion is needed. The code does not compute the response rate. It does not choose between the two counts of alumni contacted that the paper prints.

## 6. Choices the paper does not state
- Which answers are unusable (page 4 says that unusable or blank submissions lower the count for some questions). Default: a blank, or any text that is not a printed option, is left out of that question only. Switch `unusable`; other value: also leave out respondents with no usable gender, location or age answer, the three questions that share the count 1,046.
- Base of the shares of pages 5 to 20. Default: respondents with a usable answer to the question (the printed shares add to 100 within rounding). Switch `denominator`; other value: every usable response.
- Base of a multi-select question (positions, reasons for excitement and concern, impact on the industry, where generative AI is used). Default: respondents who chose at least one option. Switch `multi_base`.
- Base of the crosstabs. Default: every member of the group, with a usable answer or not. This is our reading of the printed columns of page 22, which add to less than 100 (66.7 for ages 11 to 20, 93.8 for over 80); the paper does not state the base. The switch was added to the frozen note at 15:09:26 Pacific time on 29 December 2026, after the note was first written (15:06:52) and before any of our code had run. Switch `crosstab_base`; other value: usable answers only. The chi-square uses usable answers only, which fits the printed degrees of freedom.
- Weights: none, since the paper names none. Switch `weights` takes the name of a weight column.
- Which questions are multi-select: positions (page 9 says several can be chosen), and the four questions whose printed shares add to more than 100 percent.
- Rounding: whole percents for pages 5 to 20, one decimal for the crosstabs, half up.
The counts of alumni, as the paper prints them: the survey was sent to all 62,870 alumni with active e-mail addresses (pages 3 and 4). Page 4 also says that out of 40,000 alumni contacted, 1,207 usable responses came back, an 8 percent response rate. The code uses neither count.
Every choice with its place is in `out/choices.tsv`.

## 7. How to get the data
- The paper: arXiv, https://arxiv.org/pdf/2404.04543v1, free. Its sha256 is in `inputs/SOURCES.tsv`.
- The answer records: held by the authors and the school, not public. Access would have to be asked of the authors. None were obtained in this improvement. The repository holds no data.

## 8. How to run it
Python 3.11 with pypdf 7.4.2 (`pip install pypdf`), otherwise the standard library. From the folder `improved/`:
- Put the paper as `inputs/2404.04543v1.pdf` and the records as `inputs/records.csv` (layout in `inputs/README.txt`), then `python3 code/run_all.py inputs`. Outputs: `out/main.txt`, `shares.tsv`, `crosstabs.tsv`, `chisq.tsv`, `choices.tsv`. A switch: `--set denominator=all_rows`.
- Tests: `python3 test/run_tests.py`. Planted errors: `python3 test/planted.py`. Without the PDF the tests use a made-up stand-in questionnaire of the same shape (`test/standin_questionnaire.json`) and skip the test of the reader. Given the PDF as an argument, they use the paper's labels and test the reader too.
- Made-up records: `python3 test/make_fake.py inputs/2404.04543v1.pdf <out csv>`, or with `test/standin_questionnaire.json` in place of the PDF.

## 9. Files
- `code/`: `run_all.py` (one command), `survey.py` (shares, crosstabs, chi-square), `questionnaire.py` (reads questions and options from the PDF), `settings.json` (switches and their places in the paper).
- `test/`: `run_tests.py`, `independent.py` (second implementation), `make_fake.py` (made-up records), `planted.py` (planted errors), `standin_questionnaire.json` (made-up questions and options of the paper's shape, for tests without the PDF), `printed_page22.tsv` (the printed crosstab of page 22 and the printed age shares of page 8, for the diagnostic only).
- `inputs/`: `SOURCES.tsv`, `README.txt`; no data.
- `log/`: `frozen.txt`, the choices and tests written before any run.
- `out/`: `checks.txt`, `planted.txt`, `choices.tsv`, `clean-run.txt`.
- No `original/` folder: the authors published no code.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 3 of 6, does not change.
