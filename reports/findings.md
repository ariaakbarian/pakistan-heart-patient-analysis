# Stage 1 findings

These findings describe the exact source file documented in
[data/README.md](../data/README.md).

| Finding | Value |
| --- | ---: |
| Raw rows | 368 |
| Source columns | 60 |
| Exact duplicate rows removed | 214 |
| Remaining unique full records | 154 |
| Distinct laboratory vectors | 48 |
| Laboratory groups containing both outcome values | 19 |
| Explicit missing cells | 0 |
| Numeric / categorical input columns transformed | 24 / 20 |
| Transformed feature dimensions | 71 |

![Data quality overview](figures/data_overview.png)

Recorded outcome value 1 appears in 80/368 raw rows (21.7%) and 27/154 unique
records (17.5%). These are file proportions, not estimates of population mortality.
Different deduplication choices change the apparent outcome distribution.

## Laboratory relationships

Correlations use one vote per distinct laboratory vector.

| Pair | Spearman ρ |
| --- | ---: |
| MCV / MCH | 0.902 |
| CPK / CK-MB | 0.803 |
| Hemoglobin / PCV | 0.775 |
| RBC / Hemoglobin | 0.708 |
| RBC / PCV | 0.702 |
| Blood urea / Serum creatinine | 0.618 |

![Laboratory correlation matrix](figures/lab_correlation.png)

See the complete [pair table](tables/correlation_pairs.csv). These are descriptive
relationships; repeated or derived measurements may explain some associations.

## Cluster sensitivity

The displayed solution uses standard scaling and two clusters with 26 and 22
laboratory vectors. Its silhouette score is 0.120. The robust-scaled two-cluster
score of 0.893 comes from splitting 47 vectors from one unusual vector, so it was
not retained as a useful grouping. See the [comparison table](tables/cluster_comparison.csv).

![Exploratory laboratory clusters](figures/lab_clusters.png)

Two PCA components account for 33.3% of scaled laboratory variance. Neither the
projection nor the cluster assignment establishes clinical subgroups. The small,
repetitive dataset and sensitivity to scaling limit the strength of conclusions.

The next substantive step is to clarify provenance and ambiguous fields, then
define a prediction task and group-aware evaluation protocol.
