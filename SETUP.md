\# Problem A — The Reconciler



\## Run

&#x20;   ./run.sh register\_a.csv register\_b.csv matches.csv



\## Requirements

\- Python 3.10+

\- pandas, rapidfuzz



\## Install

`run.sh` checks for pandas and rapidfuzz; if missing, it runs `pip install -r requirements.txt`.

If the machine has no internet and no pandas, install from `wheels/` manually:



&#x20;   pip install --no-index --find-links wheels -r requirements.txt



\## What it does

1\. Normalizes company names: lowercase, strip legal suffixes (Ltd, SARL, GmbH, AG, KK, ...), expand common abbreviations (O/S -> overseas, Infra -> Infrastructure, Engg -> Engineering, Pharma -> Pharmaceuticals, ...), remove punctuation.

2\. Blocks candidates by first 4 chars of normalized name.

3\. Scores with RapidFuzz WRatio, keeps pairs >= 92.

4\. Filters out pairs where both jurisdictions are present and differ.

5\. Keeps the single highest-scoring B match per A row.



\## Runtime

\~40 s on the author's machine (single core, warm cache).



\## Expected score

Measured on `sample\_key.csv` (2,500 A rows, 1,649 real matches, \~920 negatives):

Precision 0.910, Recall 0.855, F1 0.882.

