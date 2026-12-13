# Pakistan Heart Patient Analysis

**A reproducible data quality audit and exploratory analysis of cardiac patient records from Pakistan.**

This project examines what the dataset can support before predictive modeling:
duplicate records, inconsistent values, feature relationships, and exploratory
laboratory profiles. The current release covers preparation and pattern discovery.
Predictive modeling is planned; no model performance is claimed.

**Stack:** Python · pandas · NumPy · scikit-learn · SciPy · Matplotlib

![Dataset quality overview](reports/figures/data_overview.png)

## Main findings

| Audit item | Observed result |
| --- | ---: |
| Source rows / columns | 368 / 60 |
| Exact duplicate rows beyond the first copy | 214 (58.2%) |
| Unique full records after deduplication | 154 |
| Distinct laboratory vectors | 48 |
| Laboratory groups containing both recorded outcome values | 19 |
| Explicit missing cells in the source | 0 |

**The main limitation is repetition.** A row cannot be assumed to represent an
independent patient. Repeated laboratory vectors across demographic records make
ordinary random train/test splitting an unreliable starting point. Laboratory
similarity groups are provided for future conservative evaluation; they are not
verified patient identifiers.

The strongest observed laboratory correlations include MCV–MCH (Spearman
ρ ≈ 0.90), CPK–CK-MB (≈ 0.80), and hemoglobin–PCV (≈ 0.78), calculated with equal
weight per distinct laboratory vector. These are descriptive associations.

KMeans was compared for 2–6 clusters under two scaling methods. The retained
two-cluster illustration has a silhouette score of approximately **0.12**:
separation is weak. A much higher score under robust scaling merely isolated one
unusual profile. No clinical risk labels are assigned to the clusters.

![Laboratory profile exploration](reports/figures/lab_clusters.png)

## What is implemented

- Schema checks, consistent column names, and typographic text cleanup.
- Deduplication with a complete source-row traceability table.
- Explicit continuous/categorical feature roles and one-hot encoding of category codes.
- Standard scaling and an alternative median/IQR transformation for exploration.
- Review flags for inconsistent age bins, mixed scales, and extreme recorded values.
- Descriptive statistics and Spearman correlations on distinct laboratory vectors.
- KMeans sensitivity comparison and PCA visualization.
- Persian HTML reports, including an offline report with embedded figures.
- An unfitted preprocessing template for future training folds.

## Quick start

The analysis was run with **Python 3.14.5**. The tested dependency versions are
listed in [requirements.txt](requirements.txt).

```bash
python -m venv .venv
```

Activate the environment:

| Platform | Command |
| --- | --- |
| Windows PowerShell | `.venv\Scripts\Activate.ps1` |
| macOS / Linux | `source .venv/bin/activate` |

Install the project from the repository root:

```bash
python -m pip install -e .
```

Obtain the source CSV using [data/README.md](data/README.md), place it at
`data/raw/the-heart-failure-prediction-pakistan.csv`, then run:

```bash
heart-patient-analysis
```

Alternative entry points:

```bash
python -m heart_patient_analysis
python src/prepare_and_explore.py
```

Custom paths are supported:

```bash
heart-patient-analysis --input path/to/source.csv --output outputs/custom_run
```

Open `outputs/stage1/report_fa_standalone.html` after a successful run. This file
contains its own figures and can be viewed offline. Output details are documented
in [docs/outputs.md](docs/outputs.md).

## Repository layout

| Path | Purpose |
| --- | --- |
| `src/heart_patient_analysis/` | Installable analysis package and CLI |
| `src/prepare_and_explore.py` | Compatibility entry point |
| `data/raw/` | Local source CSV; excluded from Git |
| `data/README.md` | Dataset source, acquisition, and checksum |
| `outputs/` | Regenerated data, tables, reports, and artifacts; excluded from Git |
| `reports/figures/` | Selected aggregate figures displayed in this README |
| `reports/tables/` | Aggregate correlation and clustering comparisons |
| `reports/summary.json` | Audit counts, analysis settings, and software versions |
| `docs/methodology.md` | Analysis decisions and limitations |
| `docs/outputs.md` | Generated artifact reference |
| `docs/github_setup_fa.md` | GitHub publishing instructions in Persian |

## Methodology and limits

The original CSV is preserved. Deduplication is an explicit analysis choice,
not proof that identical records are accidental copies. Uncertain values are
flagged rather than corrected by guesswork. `BP`, `NEUTROPHIL`, and `M.C.H.C` are
held aside from the principal transformations because their notation or scale
needs verification. No IQR flag automatically deletes a record.

Outcome, follow-up, and treatment/reaction columns do not enter clustering.
The full-data scalers are **exploratory artifacts**. They must be refitted only
within training folds once the target, prediction time, and evaluation plan are
defined. This project does not establish clinical validity.

See [methodology](docs/methodology.md) and the [stage 1 findings](reports/findings.md)
for the detailed interpretation.

## Next steps

- [x] Audit data quality and repeated records.
- [x] Prepare traceable data transformations.
- [x] Explore correlations and clustering sensitivity.
- [ ] Resolve source units, coded fields, and the origin of repeated records.
- [ ] Define the prediction target, timing, and outcome horizon.
- [ ] Establish group-aware evaluation and simple baselines.
- [ ] Compare candidate models and report uncertainty and calibration.

## Data source and license

The source is [The Heart Failure Prediction, Pakistan on Open Data Pakistan](https://opendata.com.pk/dataset/the-heart-failure-prediction-pakistan),
which attributes the dataset to **Asghar Ali Khan** and links to
[Kaggle](https://www.kaggle.com/datasets/asgharalikhan/mortality-rate-heart-patient-pakistan-hospital).
The checked CSV contains 368 rows and 60 columns; it is not the frequently used
299-patient heart failure dataset.

Project code is available under the [MIT License](LICENSE). The source data is
separate from that license; source and row-level derived data are not included
in the public repository. Selected aggregate findings and figures are included.
