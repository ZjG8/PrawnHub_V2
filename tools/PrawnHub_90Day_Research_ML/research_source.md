# Research source and data transcription

**Study:** Kumari, L. C. H., Naik, K. M., and Reddy, M. S. (2018). “Growth Potentials of Pacific Shrimp *Litopenaeus vannamei* Under Different Stocking Densities with Probiotics Application.” *Asian Journal of Science and Technology*, 9(2), 7681–7686.

**Original PDF:** [Journal article PDF](https://www.journalajst.com/sites/default/files/issues-pdf/5736.pdf)

**Dataset source:** Table 1, “Growth patterns Body weights (g) of shrimp *L. vannamei* at different stocking densities,” printed page 7682. The table gives four groups: 20 pcs/m² control, 20 pcs/m² with probiotics, 40 pcs/m² control, and 40 pcs/m² with probiotics. The paper reports mean ± SD of six individual observations. Values were transcribed at DOC0, 30, 45, 60, 75, and 90. DOC0 is printed as 0.65 for all four groups without a standard deviation in the table; the CSV therefore leaves `sd_g` blank at DOC0.

The probiotic groups received the study's soil, water, and feed probiotic regimen. The encoded Yes/No feature represents the study's treatment group, not a randomized estimate of the causal effect of probiotics.

## Source context and limits

- The study describes four ponds: one pond per density × probiotic condition. Treatment is consequently confounded with pond-level differences; the 24 CSV rows are repeated time points from four ponds, not 24 independent culture experiments.
- The paper reports six individual observations contributing to each mean ± SD, but the row-level individual measurements are not published in Table 1. The model target is the published group mean, not individual prawn weight.
- The study continued for approximately 120 days. This demonstration uses only the reported DOC0–90 portion.
- These data are published research data, not PrawnHub farm data. They cannot validate performance on a different farm or production system.
- The demonstration's 75/90-day chronological holdout has eight group-level test records but only two held-out time points from the same four ponds. Its metrics are descriptive only.

## Transcription check

The four body-weight columns and values in `dataset.csv` follow the Table 1 order. PDC annotations printed on following lines are not weight observations and are not included. Standard deviations are stored separately for context and are not model features or targets.
