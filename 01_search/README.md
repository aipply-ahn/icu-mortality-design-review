# 01_search

One search expression, translated for each database, run on November 2, 2026, without date, language or publication-type
limits (Supplementary Table S1).

| File | Content |
|---|---|
| `search_strategy.csv` | Expressions as executed and the records returned by each source |
| `deduplicated_records.csv` | The 38,469 records after removal of duplicates (DOI, PMID, normalized title): bibliographic metadata, source databases, publication-type labels and whether the type rule removed the record. Abstracts are not included. |
| `publication_type_update_removed.csv` | 363 records removed by the publisher document types checked after the first rule pass |
| `prisma_flow.json` | Counts of every step of the selection flow (Figure 1), with a note on how they are reconciled from record IDs |
| `scripts/` | Download (`download_v6.py`), publication-type rules (`screen_rules.py`, `publisher_doc_types.py`, `apply_type_update.py`) |

Flow: identified 80,660 (PubMed 20,370, Europe PMC 22,210, OpenAlex 38,080);
duplicates 42,191; publication-type rules 9,802; screened 28,667.
`common.py` (HTTP helpers with the contact address) is replaced by `common_stub.py`; API keys are never stored here.
