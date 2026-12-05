## Task: Create a Separate Literature-Based Harvest Reference Dataset

Create a structured RRL reference dataset for PrawnHub using only verifiable literature sources.

### Project context
Farm weight ranges are actual manual observations from the indoor prawn farm. They must remain separate from literature references.

### Verified sources to include

**Source 1: BFAR (2022)**
Title: National Shrimp Industry Roadmap.
Source: Bureau of Fisheries and Aquatic Resources.
Relevant content, page 53:
- Initial partial harvest: approximately 15 g per piece, with 20% of stocks initially harvested.
- Approximately 90 DOC: 18–20 g per piece, with 50% harvested.
- Final harvest: 25–30 g per piece.

**Source 2: Clapano et al. (2022)**
Title: Typology of Smallholder and Commercial Shrimp (Penaeus vannamei) Farms, including Threats and Challenges in Davao Region, Philippines.
Journal: Sustainability, 14(9), 5713.
DOI: https://doi.org/10.3390/su14095713
Relevant findings:
- Marketable size generally starts at 10 g average body weight.
- Preferred harvest size: 20–25 g average body weight.
- Smallholder farm harvest weights: 14–30 g.
- Commercial farm average harvested body weight: 27–35 g.

### Implementation requirements

1. Create a separate file:
   `tools/data/prawnhub_rrl_harvest_references.csv`

2. Include fields:
   - reference_id
   - author_or_organization
   - publication_year
   - title
   - species
   - reference_category
   - weight_min_g
   - weight_max_g
   - days_of_culture
   - harvest_percentage
   - reported_context
   - source_page_or_section
   - doi_or_url
   - verification_status

3. Preserve the distinction between:
   - Marketable size
   - Preferred harvest size
   - Partial-harvest reference
   - Final-harvest reference
   - Reported farm harvest-weight range

4. Use null for information a source does not provide. Do not invent missing DOC, harvest percentages, or thresholds.

5. Do not turn these references into farm observations or ML training targets.

6. Do not automatically assign a universal growth stage from these values.

7. Do not modify existing farm datasets, Android code, Firebase, or firmware.

8. Create:
   `tools/data/rrl_reference_traceability_report.md`

The report must document each source, its extracted values, source location, limitations, and verification status.

### Important
Do not include previously mentioned DA-NFRDI or SEAFDEC harvest figures unless their exact original publications and reported values can be verified.

Run a validation of the new CSV and report the number of reference entries created.