# RRL Harvest Reference Traceability Report

Created: 2026-11-16  
Dataset: `tools/data/prawnhub_rrl_harvest_references.csv`  
Reference entries: 7

**Status: LITERATURE-REFERENCE CLASSIFICATION ONLY — NOT A MODEL PREDICTION, FARM OBSERVATION, POPULATION ESTIMATE, OR AUTOMATIC HARVEST RECOMMENDATION.**

## Final classification and reproducibility

Each row is classified exclusively by the source's reported context (`partial-harvest reference`, `final-harvest reference`, `marketable-size reference`, `preferred-harvest reference`, or descriptive reported farm average body-weight range). These classifications are citation labels, not rules for PrawnHub and are never compared as if they were the experimental model's five-prawn sample-range endpoints.

- Input SHA-256: `57b20acf5e15c966e9da39dbb4240e2e7fd0727b82c2844e9f5868b1497de6bc`
- Recheck it from the repository root: `Get-FileHash tools/data/prawnhub_rrl_harvest_references.csv -Algorithm SHA256`
- The CSV has 7 data rows and 13 source/provenance fields. Preserve literal `null` values; they mean the source did not report that fact and must not be imputed.

## Purpose and separation

This dataset is a separately maintained literature/reference table for
comparison and possible future harvest-readiness research. It is not a farm
observation dataset, does not supply any ML training target, and must not be
joined into farm measurements as if its values were observed prawn weights.

The farm range datasets remain unchanged. Their manual five-prawn ranges are
farm records; these seven entries are published reference information about
other farms/industry practice. No universal growth stage or harvest decision
is assigned from the reference values.

## Source 1 — BFAR (2022)

- Organization: Bureau of Fisheries and Aquatic Resources (BFAR)
- Title: *National Shrimp Industry Roadmap*
- Exact source location: p. 53, section `vii) Harvesting`
- Primary source URL: <https://www.bfar.da.gov.ph/wp-content/uploads/2022/11/Shrimp-Roadmap.pdf>
- Verification status: `verified_primary_source`

The official BFAR PDF states that *Penaeus vannamei* may be partially
harvested: 20% of stock at an average 15 g/piece, then 50% at 90 DOC and
18–20 g/piece, with final harvest at 25–30 g/piece. These were transcribed as
three entries:

| Reference ID | Category | Weight (g/piece) | DOC | Harvest percentage |
| --- | --- | ---: | ---: | ---: |
| `BFAR-2022-PARTIAL-INITIAL` | Partial harvest | 15 | null | 20 |
| `BFAR-2022-PARTIAL-DOC90` | Partial harvest | 18–20 | 90 | 50 |
| `BFAR-2022-FINAL` | Final harvest | 25–30 | null | null |

The source does not report DOC for the initial or final entries, so the CSV
uses literal `null`; it does not infer a timing value.

## Source 2 — Clapano et al. (2022)

- Authors: Misael B. Clapano, Jenie Mae T. Diuyan, France Guillian B. Rapiz,
  and Edison D. Macusi
- Title: *Typology of Smallholder and Commercial Shrimp (Penaeus vannamei)
  Farms, including Threats and Challenges in Davao Region, Philippines*
- Journal: *Sustainability*, 14(9), 5713
- DOI: <https://doi.org/10.3390/su14095713>
- Exact source locations: Section 4.2 (`Cultural Practices`) and Table 1
  (`Farming characteristics`)
- Verification status: `verified_publisher_source`

The publisher page reports marketable size as 10 g ABW and above, a preferred
harvest size around 20–25 g ABW, and Table 1 reports average body-weight
ranges of 14–30 g for smallholder farms and 27–35 g for commercial farms.
Those findings were transcribed as four entries:

| Reference ID | Category | Weight (g) | DOC | Harvest percentage |
| --- | --- | ---: | --- | --- |
| `CLAPANO-2022-MARKETABLE` | Marketable size | 10 and above | null | null |
| `CLAPANO-2022-PREFERRED` | Preferred harvest size | 20–25 | null | null |
| `CLAPANO-2022-SMALLHOLDER` | Reported farm average body-weight range | 14–30 | 70–110 | null |
| `CLAPANO-2022-COMMERCIAL` | Reported farm average body-weight range | 27–35 | 80–100 | null |

The smallholder and commercial DOC ranges are retained only because Table 1
reports each farm type's culture-period range alongside its average body
weight. The 14–30 g and 27–35 g values are reported **average body-weight
ranges** for the respective farm types, not intervals describing individual
shrimp weights. The culture-period ranges are descriptive study context, not
harvest recommendations or a rule for PrawnHub.

## Data conventions and limitations

- `null` is literal text in the CSV for a fact the cited source does not
  provide; it is never a zero or inferred value.
- A minimum of 10 g with `weight_max_g=null` means “10 g and above,” not a
  closed 10 g interval.
- The references concern *Penaeus vannamei* in Philippine industry/Davao study
  contexts. Their applicability depends on species confirmation, production
  system, stocking density, health, market conditions, and local management.
- None of the references proves the size, growth rate, or readiness of any
  PrawnHub culture. They must not be converted into farm observations, target
  labels, automatic stages, or deployment logic.
- DA-NFRDI and SEAFDEC figures are deliberately excluded because their exact
  original publications and reported values were not verified for this task.

## Validation performed

The CSV was validated for the required 13 columns, unique `reference_id`
values, supported categories, numeric/ordered weight bounds when present,
valid DOC/harvest-percentage forms or literal `null`, and non-empty source and
verification fields. Result: **7 valid reference entries created; 0 errors.**
