# Catalogue absence is not registration absence — data and code archive

Archive accompanying the manuscript:

> **Catalogue absence is not registration absence: 69 of 132 self-reported population-based cancer registries are outside the CI5 catalogues**
> Fan Jiang. Submitted to *Annals of Internal Medicine* (2026-12).

All files needed to reproduce the numbers reported in the manuscript and its
supplementary material are in this repository. Source datasets themselves
(Global Cancer Observatory / GLOBOCAN, IARC CI5, WHO Global Health Observatory,
WHO country-capacity survey, World Bank, UNDP, ICCP, Chen et al. cost model)
are public and are described in the Data availability statement; this repo holds
the **compiled** tables derived from them plus the analysis and figure scripts.

## Layout

| Path | Content |
|---|---|
| `tables/master_v7_by_country.csv` | Compiled 185-entity master table (GLOBOCAN cases/ASRs, CI5 correspondence, survey status, WHO region, income, service/policy/cost indicators) |
| `tables/Supp_Table_S1_crosswalk.csv` | Entity-level CI5 correspondence table (Supplementary Table S1) |
| `tables/Supp_Table_S11_rpi_ranking.csv` | Registry Gap Priority Index ranking of the 69 (Supplementary Table S11) |
| `tables/Supp_Table_S12_group_assignment.csv` | Ward clustering group assignment (Supplementary Table S12) |
| `tables/Supp_Table_S13_catalogue_pool.csv` | CI5plus catalogue-pool source data (Supplementary Table S13) |
| `tables/Supp_Table_S15_archive_hashes.csv` | SHA-256 hashes of archived files (Supplementary Table S15) |
| `source_data/Fig1_*.csv` | Source data behind every panel of Figure 1 |
| `scripts/*.py` | Cleaning, analysis and figure-rendering scripts |

## Reproducing Figure 1

```
python scripts/render_fig1_v11_13panel.py
```

Reads `source_data/`, writes PNG/PDF/SVG/TIFF plus the panel-alignment audit JSON.

## Notes

- Reference-year convention: GLOBOCAN 2022 release (reference year 2022) vs
  GLOBOCAN 2024 release (reference year 2024); the manuscript reports the
  **two-year ASR change** between releases, which combines release-to-release
  methodological revision with real change over the two intervening years.
- CI5-XII enumeration: 460 registries / 65 countries / 589 populations
  (IARC Scientific Publication No. 169, Chapter 1, Table 1.1).

## Citation

Please cite the manuscript (DOI on publication). No licence is granted for
reuse of the compiled tables beyond verification of the published results.
