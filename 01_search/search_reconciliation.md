# Search reconciliation (prompt 84)

Everything here was recomputed read-only from the retained raw files. Full locators are in `search_reconciliation.json`.

## Counts
| Source | Hits | Unique | Retained rows |
|---|---|---|---|
| Europe PMC (2026-09-12) | A 7,994 + B 9,034 | 14,128 (7,994 + 9,034 − 2,900 overlap) | 14,128 |
| PubMed initial (2026-09-12) | 6,860 | 6,860 PMIDs | 189 (only PMIDs missing from EPMC were fetched: 190 missing, 189 returned) |
| OpenAlex (2026-09-12) | 19,584 (sum over 16 terms) | 13,986 | 13,986 |
| PubMed supplement | 587 XML records = 585 PubmedArticle + 2 PubmedBookArticle | 587 PMIDs | 587 |

**Total identified:** 14,128 + 6,860 + 13,986 + 587 = **35,561**. The reviewer's 35,559 used 585, so the 2-record gap is the two book records (PMIDs 38976624 and 34255444). **Nothing is left unexplained.** Adding citation searching (+8) gives 35,569.

**Duplicates:** 14,322 + 126 + 5 = 14,453.
- **14,322** = 34,974 − 20,652 (the `corpus.json` n). By source this is 23 (EPMC) + 6,713 (PubMed) + 7,586 (OpenAlex).
- **126** = 124 PMID matches + 2 title matches.
- **5** = citation records already in the registry. I checked this independently.

**Unresolved:** the code matched the 126 against the *active taxonomy*, not the 20,652-record registry. Checked against the registry (PMID, DOI or title), 283 of the 587 overlap, including 158 of the 461 marked "new". Deduplicating against the registry would give 14,610 duplicates and 20,959 records screened, not 21,116.

## Filters and dates
- **Year, language and publication-type limits:** none in any initial request.
  - The request strings contain only query, format, paging, select and cursor parameters.
  - Retained records span 1975–2026 and include non-English records.
  - These are current scripts, not historical request logs.
- **Supplement query conflict:** the stored query text ends `AND (1900:2019[dp])`, but 539 of the 585 XML articles are from after 2019. The stored text therefore is not the exact query that produced the XML.
- **Initial search date:** 2026-09-12, from the JSON `searched_on` field.
- **Update search date:** not logged. It falls between 2026-09-12 (latest DateRevised in the XML) and 2026-09-14 (hard-coded audit date and folder name; the file mtime is filesystem-only evidence).

## Pediatric term
"Pediatric Intensive Care database" is the full name of the public PIC database. It is one of 16 dataset-name anchors.
- In OpenAlex it matched 39 records (34 new).
- None of the 12 pediatric/neonatal records in the broad set reached full-text assessment, and no title among the 183 included reports is pediatric.
- The supplement excluded 23 records as pediatric.
- Age verification for the 183 is still pending (`NOT_YET_REVIEWED`).

## Anchoring
- **Initial searches:** every one requires a public-database name.
- **Supplementary PubMed search:** not anchored to database names, so it can find institutional data. All 31 included-ledger studies that use institutional or non-anchor data came through this route or citation searching.

## Suggested text
**Methods 2.1.** "On 12 September 2026 we searched Europe PMC (two layers: title/abstract database names, 7,994 hits; database names AND mortality AND machine-learning terms in any field, 9,034 hits; 14,128 unique), PubMed (title/abstract database names; 6,860 PMIDs) and OpenAlex (16 separate title/abstract phrase searches; 13,986 unique). The initial searches were anchored to the names of public ICU databases (MIMIC, eICU-CRD, AmsterdamUMCdb, HiRID, SICdb, PIC). 'Pediatric Intensive Care database' is the name of the PIC database, and pediatric records were excluded at screening. No publication-year, language or publication-type limits were applied in the search requests. A supplementary PubMed search not restricted to database names (ICU AND mortality/survival AND temporal AND machine-learning terms in title/abstract) returned 587 records (585 articles, 2 book records). Backward citation searching added 8 records."

**PRISMA caption.** "Records identified from databases (n = 35,561) = Europe PMC 14,128 + PubMed 6,860 + OpenAlex 13,986 + supplementary PubMed 587 (585 articles + 2 book records); citation searching n = 8. Duplicates removed (n = 14,453) = 14,322 within the initial searches + 126 supplementary records matched to previously screened studies + 5 citation records already identified."

**Limitation.** "The supplementary PubMed search date was not logged; retained metadata place it between 12 and 14 September 2026. The stored query text contains a 1900–2019 publication-date limit that is inconsistent with the retrieved records, so its exact executed form cannot be reproduced. Supplementary records were deduplicated against previously screened studies rather than the full initial registry; 157 further records overlap with that registry."
