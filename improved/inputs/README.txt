This folder holds no data of the authors. Put here the paper, 2404.04543v1.pdf (https://arxiv.org/pdf/2404.04543v1), and the answer
records as records.csv, or name the records with --records. The records are not public.

Layout of records.csv (the paper describes none; this is ours): a header row, then one row per usable response. Columns, by name:
gender, org_size, industry, age, position, location, ai_feeling, excite_reasons, concern_reasons, industry_impact, genai_where,
org_genai, benefit_ind_org, benefit_leaders, career_feeling, agi_when (the 16 questions of pages 5 to 20, in that order; code/settings.json).
Other columns are ignored. A single-choice cell holds the answer option exactly as the paper prints it; a multi-select cell (position,
excite_reasons, concern_reasons, industry_impact, genai_where) holds the chosen options joined by " | "; an empty cell is no answer.
Any other text counts as unusable for that question. python3 test/make_fake.py <paper pdf> <out csv> writes made-up records of this layout.
