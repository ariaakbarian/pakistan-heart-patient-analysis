# Generated outputs

The default command writes to `outputs/stage1/`. These files stay local and can
be recreated from the documented source file.

| Relative path | Contents |
| --- | --- |
| `report_fa_standalone.html` | Offline Persian report with embedded figures |
| `report_fa.html` | Smaller Persian report using sibling `figures/` files |
| `summary.json` | Source checksum, audit counts, settings, and versions |
| `data/cleaned_unique.csv` | Unique records; original values retained |
| `data/exploratory_standardized_encoded.csv` | Full-data Z-scores and one-hot encoding; exploration only |
| `data/exploratory_robust_numeric.csv` | Alternative median/IQR scaling of continuous features |
| `data/exploratory_lab_profile_clusters.csv` | Distinct laboratory vectors and cluster/PCA coordinates |
| `data/record_cluster_membership.csv` | Link from unique records to exploratory profile clusters |
| `tables/duplicate_mapping.csv` | Each CSV line and its representative line |
| `tables/data_dictionary.csv` | Column names, roles, types, and handling notes |
| `tables/review_flags.csv` | Unresolved values requiring source review |
| `tables/iqr_flags_not_deleted.csv` | Statistical outliers retained in the analysis |
| `tables/numeric_summary.csv` | Continuous-feature descriptive statistics |
| `tables/categorical_frequencies.csv` | Category frequencies on unique full records |
| `tables/lab_profile_groups.csv` | Repetition and recorded-outcome variation within groups |
| `tables/lab_profile_spearman.csv` | Laboratory correlation matrix |
| `tables/correlation_pairs.csv` | Feature pairs sorted by absolute correlation |
| `tables/outcome_descriptive_only.csv` | Recorded outcome proportions before/after deduplication |
| `tables/cluster_comparison.csv` | k, scaler, silhouette, seed agreement, and smallest cluster |
| `tables/cluster_lab_medians.csv` | Laboratory medians in each displayed cluster |
| `figures/` | PNG quality, correlation, and cluster figures |
| `artifacts/feature_policy.json` | Explicit included and held-aside columns |
| `artifacts/unfitted_preprocessor_for_future_training.joblib` | Unfitted training template |
| `artifacts/exploratory_preprocessor_DO_NOT_USE_FOR_MODEL_TEST.joblib` | Fitted exploration artifact |

`source_csv_line` counts the header as line 1. `record_id` identifies a unique
analysis row, not a patient. `lab_profile_group` identifies identical recorded
laboratory vectors, not a confirmed patient or clinical category.

The pipeline checks row accounting, uniqueness, finite transformed values,
cluster membership completeness, and separation of outcome/timing fields from
unsupervised inputs. These are integrity checks, not clinical validation.

The selected aggregate assets under `reports/` are a checked snapshot of stage 1.
After changing the analysis, review and refresh that snapshot deliberately rather
than committing every generated artifact.
