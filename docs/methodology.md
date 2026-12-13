# Analysis methodology

## Scope

This release is exploratory. The predictive target remains undecided. The
`Mortality` column is summarized as recorded values 0 and 1; its coding, event
timing, and follow-up horizon require source confirmation before modeling.

## Preparation

1. Validate CSV row widths and reject collisions in standardized column names.
2. Standardize column names and text casing/spacing without interpreting medical abbreviations.
3. Preserve the negative category `NO`; it is not a missing-value marker.
4. Remove identical rows for the analysis copy and record every source-to-representative mapping.
5. Assign reproducible similarity groups from all 21 recorded laboratory fields.
6. Preserve uncertain original values and create review flags.
7. Transform 24 continuous features and one-hot encode 20 categorical features.

These operations produced 154 unique records and 71 transformed feature columns.
The original input remains unchanged. The feature policy is explicit in
`src/heart_patient_analysis/policy.py` and exported with every run.

## Unresolved fields

| Field | Observation | Current handling |
| --- | --- | --- |
| `Family.History` / `F.History` | Exact equivalent encodings in this file | Use one encoding |
| `Age.Group` | Age 77 appears in bin 21–30 | Preserve and flag; exclude redundant age bin |
| `BP` | Values such as 100.6 and 190.11 | Preserve; exclude from principal transforms |
| `NEUTROPHIL` | Fractional values coexist with 83 | Preserve; exclude from principal transforms |
| `M.C.H.C` | Undocumented scale | Preserve; exclude from principal transforms |
| `S.Cr` / `B.Urea` | Extreme recorded values | Flag for review; do not infer corrections |
| Free text | Inconsistent clinical abbreviations | Typographic cleanup only; retain for later work |
| Treatment / reaction / follow-up | Uncertain time of availability | Exclude from unsupervised analysis |

IQR flags are statistical diagnostics, not evidence of an invalid clinical value.
No winsorization, synthetic resampling, or outcome-driven feature selection is used.

## Correlation and clustering

Repeated laboratory vectors are given equal weight, producing 48 distinct vectors
for correlation and clustering. This reduces repeated-vector weighting; it does
not establish statistical independence or identify individual patients.

Spearman correlations are descriptive and have no causal interpretation. Some
blood indices are naturally or mathematically related. No hypothesis tests are
reported as proof of clinically meaningful effects.

KMeans is compared at k=2 through k=6 with StandardScaler and RobustScaler.
Each configuration is rerun with seeds 42 and 7; adjusted Rand index measures
agreement between those two runs only. It is not a full stability analysis.
The displayed solution maximizes silhouette among candidates with at least
three distinct laboratory vectors in every cluster. This is an exploratory
selection rule, not evidence that the chosen number of clusters is true.

The selected standard-scaled two-cluster solution has weak separation. PCA uses
the same scaled inputs and displays only 33.3% of their variance in two components.
No clinical labels, risk strata, or outcome claims are attached to the clusters.

## Future predictive evaluation

Select the target, prediction time, and horizon first. Verify availability times
and units, investigate repeated records, and obtain real patient IDs if possible.
Keep conservative laboratory groups together in any evaluation, and consider
alternative grouping and deduplication choices in sensitivity analysis.

Split before fitting preprocessing. Fit imputation, encoding, scaling, feature
selection, and any resampling within each training fold. The exported unfitted
preprocessor is a template for that purpose. Never use the full-data fitted
exploratory preprocessor to evaluate held-out predictive performance.
