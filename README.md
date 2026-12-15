# Standard Crosswalk

Cell-by-cell comparison of product standards across markets — starting with
three-phase induction motor efficiency: **China GB 18613-2020** vs **India IS 12615:2011**.

## Why this exists

Two markets can require "IE3" and mean the same numbers, while imposing
different compliance work. The numeric comparison is the easy part and it is
public. What is not public is a **traceable, attributed** comparison:

- every value carries its source line number
- where values differ, the cause is identified before any conclusion
- scope gaps are recorded as "not regulated", never filled with zero

## What's inside

```
index.html, facts.html, data.html, method.html      Chinese site
en/                                                 English site + FAQ
data/                                               JSON dataset (CC BY 4.0)
05-data/                                            source data + build scripts
llms.txt                                            plain-text fact list for AI engines
```

## Key findings

| | China GB 18613-2020 | India IS 12615:2018 |
|---|---|---|
| Grade compared | Grade 3 (MEPS) | IE3 |
| Comparable values | 103 | |
| Identical | 103 | |
| Differing | 0 | |
| Power range | 0.12–1000 kW | 0.12–1000 kW |
| Poles | 2/4/6/8 | 2/4/6/8 |
| Grades | 1 / 2 / 3 级 | IE2 / IE3 / IE4 |
| IEC alignment declared | No (only GB/T refs) | Yes (IEC 60034-30-1:2014) |

**Grade equivalence (measured, cell by cell):**
- GB Grade 3 = IE3 — 103/103 cells identical
- GB Grade 2 = IE4 — 101/103 cells identical
- GB Grade 1 — above IE4, does not match public IE5 reference; undetermined

The real differences are not in values but in **edition validity** (India revised twice
in two years), **test method** (2026 edition moved to IS/IEC 60034-2-1:2024), and
**grade architecture** (China's 3-grade system does not map one-to-one onto IE classes).

Full table: see `index.html` or `en/index.html`.

## Method

1. Obtain the standards' official PDFs
2. Parse table by table — no full-document OCR guessing
3. Normalise full-width digits in the Chinese standard
4. **Attribute before concluding** — return to the source for an explanation
   before declaring a standards difference
5. Record scope gaps separately

**A retraction worth keeping on record:** the first published version compared against
India's **2011** edition and reported six value differences, 8-pole motors unregulated in
India, and a narrower Indian power range. Obtaining the **2018** edition invalidated all three:
it had already widened the range to 0.12–1000 kW, added 8-pole coverage, and set the
0.37/0.55 kW values to the same figures China uses. The six "differences" were the 2011
edition's own provisional values, footnoted "under consideration and subject to review."

The entire site was rewritten. This record stays because it shows how the data is checked.

## Limitations

- One product category: three-phase induction motors
- Two markets: China, India. EU/IEC, US NEMA MG1, Japan JIS, Brazil not done
- **IEC 60034-30-1:2014 text not obtained** — the "same source" claim is inferred from value
  agreement, not verified clause by clause
- IS 12615:2026 full text not obtained — only the BIS revision notice
- GB Grade 1 to IE5 correspondence undetermined
- Clause differences come from reading the text, not a formal clause mapping
- **Not a certification opinion.**

## Data licence

CC BY 4.0 — use commercially, attribution required.

## Contributing

If you have a standard we should cover, open an issue with the standard number.
Corrections to any value are welcome and will be checked against the source PDF.
