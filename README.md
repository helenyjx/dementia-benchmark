# Benchmarking Performance of Long-Term Prognostic Models for Dementia Risk Using the Health and Retirement Study

This repository contains the analysis code for the manuscript *Benchmarking Performance of Long-Term Prognostic Models for Dementia Risk Using the Health and Retirement Study*. It runs the full benchmark, from raw HRS data to aggregate results, supplementary tables and manuscript figures. The raw HRS data are not included (see [Data](#data)).

## Study Design

### Design
* We compare eight models (penalized logistic regression, Gaussian naïve Bayes, decision tree, LightGBM, CatBoost, RealMLP, graph attention network and TabICL) for incident dementia over 6- and 8-year windows (2000–2006, 2000–2008, 2010–2016 and 2010–2018). The 2000 sample is used for internal validation (10 repeated stratified 60/20/20 splits) and to fit the models for temporal validation; the 2010 sample is used only for temporal evaluation. The analytic samples are 13,246 (6 years) and 12,236 (8 years) participants in 2000, and 14,123 and 11,603 in 2010.

### Outcome and Estimand
* Dementia is classified with the Langa–Weir classification of cognitive function (ADAMS-validated thresholds; normal cognition and cognitively impaired, not demented, form the no-dementia category). The variables used to derive the classification are excluded from the predictors. Vital status comes from the HRS 2022 Tracker. All participants who died before the final wave are excluded, whether or not dementia had been observed. Among participants alive at the final wave, `y = 1` is a dementia classification at one or more biennial follow-up assessments in the window, and `y = 0` is no observed dementia plus a dementia-free assessment at the final wave. Participants alive at the final wave without a final-wave assessment and without observed dementia are excluded as lost to follow-up, and participants whose outcome is otherwise unavailable are excluded as outcome not available. Missed intermediate assessments do not by themselves cause exclusion. The estimand is the 6- or 8-year risk of dementia among adults aged ≥51 years who were dementia-free at baseline, given that they were alive at the end of the window and had a known outcome. The sensitivity outcome (`any`) also keeps participants without observed dementia who had at least one dementia-free follow-up assessment and labels them as no dementia; deaths before the final wave are excluded in both definitions.

### Predictors and Imputation
* 60 predictors in seven domains (`docs/PREDICTOR_DICTIONARY.md`) give 94 model inputs: nominal predictors are one-hot encoded and "don't do" answers are kept as separate categories for 12 functional items. All eligible participants with a known outcome are analyzed regardless of predictor missingness. Missing values are imputed with miceforest (one imputed dataset per split, 20 iterations). In each split, miceforest is fitted once on the training predictors only (the outcome is never used) and applied unchanged to the validation and test subsets; the final internal model is refitted on the already-imputed training and validation data. For temporal validation, the imputation model and the prediction model are fitted on the full 2000 sample, and the 2010 sample is reserved for evaluation.

### Selection and Evaluation
* Hyperparameters (grids in `model/specs.py`; Table 1 of the manuscript) are chosen by validation AUPRC and the decision threshold by validation F1. For internal validation, the best configuration of each split is refitted on the training and validation data and evaluated once on the test subset. For temporal validation, which has no separate validation set, the configuration with the highest mean validation AUPRC across the ten splits is used with the median of its ten F1-maximizing thresholds, and the 2010 sample is evaluated once. Internal intervals use the corrected resampled t method; temporal intervals and paired differences use 2,000 household bootstrap resamples. Permutation importance is computed in the 2010 sample at the 6-year horizon (five permutations per predictor; intervals from 500 household bootstrap resamples). SHAP is a complementary analysis, exact for LightGBM and penalized logistic regression and KernelSHAP for TabICL, RealMLP and GAT.

## Repository Layout

| Path | Contents |
| --- | --- |
| `preprocessing/` | Notebooks that turn the raw HRS/RAND files into wave-level predictor tables (`preprocess_2000`, `preprocess_2002-2016`, `preprocess_2018-2020`, with `dont_do.py` and `config.py`), the wave-level dementia classification (`all_y`) and the encoded predictor schema read by `train/cohorts.py` (`data_management (2000-2006)`, `data_management (2000-2008)`). They read and write `../data/` |
| `model/` | Model classes, tuning grids and device settings |
| `train/` | Cohort and outcome construction, training-only imputation, tuning and checkpoint writing |
| `inference/` | Replay of saved models, verification, metrics and intervals, importance, SHAP, cohort and supplementary tables (`supplementary_tables.py` also writes the manuscript layouts of Supplementary Tables S12, S20, S21 and S23, using `manuscript_layout.json`) |
| `run_benchmark.py`, `run_table_sources.py`, `artifact_store.py` | Resumable coordinator (CPU plus two GPU lanes) and the table-source stage |
| `figures/` | Final manuscript figures (Fig. 1–5) and `figures/supplementary/` (Supplementary Fig. S1–S9), PNG, identical to the figures in the submitted documents |
| `figures/code/` | Scripts that rebuild these figures from the saved results (`make_paper_figures.py`; `requirements.txt` lists the packages they need). Fig. 1–5 are drawn at print size (Fig. 1 in `fig1_layouts.py`, Fig. 2–5 in `main_figures.py`). Supplementary Fig. S5 is drawn from the editable SVG template `S5_template.svg`, which `flow_svgs.py` fills with the audited counts and rasterizes with a headless Chrome. The text of Supplementary Fig. S1–S9 is enlarged by the factors in `SUPP_FONT_SCALE` (`make_paper_figures.py`, applied by `font_scale.py`) |
| `delivery/` | Saved aggregate results: audited source tables (including Table 1 and Supplementary Tables S1–S26), the manuscript layouts of Supplementary Tables S12, S20, S21 and S23, runtime summary and verification evidence |
| `docs/` | `REPRODUCIBILITY.md` (environment, seeds, data access, run order, hardware notes) and `PREDICTOR_DICTIONARY.md` (definitions, sources and coding of the 60 predictors) |
| `data/`, `artifacts/` | Input and output folders that you create when running the code; they hold participant-level data and are ignored by Git |

## Reproduce

Install the dependencies (`python -m pip install -r requirements.txt`, plus a PyTorch build matching your GPU), obtain the HRS inputs and the TabICL v1.1 checkpoint separately, and run the preprocessing notebooks in the order given in [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md). Then, from the repository root:

```sh
python run_benchmark.py --tracker /path/to/trk2022tr_r.dta --prepare-only   # cohorts, imputation caches, checks
python run_benchmark.py --tracker /path/to/trk2022tr_r.dta                  # models, metrics, importance, tables
python run_table_sources.py                                                 # missing-data comparison, predictor tables, final table sources
python figures/code/make_paper_figures.py --result artifacts --output outputs/paper_figures   # rebuilds the figures in figures/
```

Software versions, seeds and saved configurations are listed in [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md) and in Supplementary Note 3, Section 3.9. Check `--help` before starting and do not run two coordinators at once. `python delivery/verify_delivery.py` checks the saved aggregate results in `delivery/` against their recorded hashes without any HRS data.

## Data

The Health and Retirement Study (HRS) is sponsored by the National Institute on Aging (NIA U01AG009740) and conducted by the University of Michigan. HRS data are available to registered researchers at <https://hrs.isr.umich.edu>. Raw HRS files, participant-level predictions, imputation caches and fitted checkpoints are not included in this repository. The saved aggregate results in `delivery/tables/audited_sources/` are sufficient to inspect every number in the manuscript tables; the figure scripts that need per-split metrics read them from the result package or from `artifacts/` after a full run.
