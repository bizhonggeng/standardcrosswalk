# Changelog

## 2026-12-14 — first release

Initial dataset: three-phase induction motors, China vs India.

- GB 18613-2020 Table 1 parsed: 31 ratings × 4 poles × 3 grades = 372 values
- IS 12615:2011 Tables 1–3 parsed: 28 ratings × 3 poles × 3 grades = 252 values
- Cell-by-cell comparison: 66 comparisons, 60 identical, 6 differing
- All 6 differences attributed to India's provisional-value footnote (0.37/0.55 kW)
- Four clause-level differences documented (VFD concession, edition validity,
  pole coverage, test method)
- Bilingual site (Chinese / English) with six answered FAQ pages
- llms.txt and schema.org JSON-LD (Dataset, FAQPage, QAPage) for AI engines

Known gaps at this release: IS 12615:2018/:2026 texts; IEC 60034-30-1:2014 text;
all markets other than China and India.
