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

| | China GB 18613-2020 | India IS 12615:2011 |
|---|---|---|
| Grade compared | Grade 3 (MEPS) | IE3 |
| Values | 60 of 66 cells identical | |
| Differing cells | 6 — all in 0.37/0.55 kW rows, which India footnotes as provisional | |
| Pole coverage | 2/4/6/**8** | 2/4/6 |
| Power range | 0.12–1000 kW | 0.37–375 kW |
| VFD concession | none | one class lower allowed (§17.5) |
| Edition | 2021-06-01, current | 2011 superseded by 2018, 2026 |

Full table: see `index.html` or `en/index.html`.

## Method

1. Obtain the standards' official PDFs
2. Parse table by table — no full-document OCR guessing
3. Normalise full-width digits in the Chinese standard
4. **Attribute before concluding** — return to the source for an explanation
   before declaring a standards difference
5. Record scope gaps separately

**A real failure worth keeping on record:** an early comparison reported 49 value
differences. All 49 were false positives from an error in the reference table.
After correction, the six remaining differences all traced to India's own
footnote. A comparison without attribution would have produced a confident,
completely wrong conclusion.

## Limitations

- One product category: three-phase induction motors
- Two markets: China, India. EU/IEC, US NEMA MG1, Japan JIS, Brazil not done
- IS 12615:2018 and :2026 full texts not obtained — only the BIS revision notice
- IEC 60034-30-1:2014 text not obtained; "same source" is inferred from value
  agreement, not verified clause by clause
- Clause differences come from reading the text, not a formal clause mapping
- **Not a certification opinion.** Verify against the current official edition

## Data licence

CC BY 4.0 — use commercially, attribution required.

## Contributing

If you have a standard we should cover, open an issue with the standard number.
Corrections to any value are welcome and will be checked against the source PDF.
