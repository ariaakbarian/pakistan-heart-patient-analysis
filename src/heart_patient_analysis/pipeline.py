"""Reproducible exploratory analysis; no predictive models are trained."""
from __future__ import annotations

import csv
import hashlib
import json
import platform
import re
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
import sklearn
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, RobustScaler, StandardScaler

from .policy import LABS, CONTINUOUS, CATEGORICAL, EXCLUDED
from .reporting import write_report


def canonical(name):
    return re.sub(r'[^a-z0-9]+', '_', name.strip().lower()).strip('_')

def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')

def make_preprocessor():
    """For future models clone this and fit ONLY inside training/CV folds."""
    return ColumnTransformer([
        ('numeric', Pipeline([('impute', SimpleImputer(strategy='median')),
                              ('scale', StandardScaler())]), CONTINUOUS),
        ('categorical', Pipeline([('impute', SimpleImputer(strategy='most_frequent')),
                                 ('encode', OneHotEncoder(handle_unknown='ignore', sparse_output=False))]),
         CATEGORICAL)], remainder='drop', verbose_feature_names_out=True)

def main(source, out):
    out.mkdir(parents=True, exist_ok=True)
    for sub in ['data', 'tables', 'figures', 'artifacts']:
        (out / sub).mkdir(exist_ok=True)
    with source.open(encoding='utf-8-sig', newline='') as f:
        cells = list(csv.reader(f))
    if not cells or any(len(row) != len(cells[0]) for row in cells[1:]):
        raise ValueError('Malformed CSV: unequal row widths.')
    original = pd.read_csv(source)
    rename = {c: canonical(c) for c in original.columns}
    if len(set(rename.values())) != len(rename):
        raise ValueError('Column canonicalization collision.')
    raw = original.rename(columns=rename)
    normalized = raw.copy()
    text_cols = normalized.select_dtypes(include=['str', 'object']).columns
    for c in text_cols:
        normalized[c] = normalized[c].str.strip().str.replace(r'\s+', ' ', regex=True).str.upper()
        normalized[c] = normalized[c].replace({'': pd.NA, '?': pd.NA, 'N/A': pd.NA, 'NULL': pd.NA})
    # NO is a valid negative category, never a generic missing-value token.
    exact_removed = int(original.duplicated().sum())
    duplicate = normalized.duplicated(keep='first')
    representative = {}
    mapping = []
    for pos, row in normalized.iterrows():
        key = tuple(None if pd.isna(x) else x for x in row)
        if key not in representative:
            representative[key] = int(pos + 2)
        mapping.append({'source_csv_line': int(pos + 2), 'representative_csv_line': representative[key],
                        'removed_duplicate': bool(duplicate.iloc[pos])})
    pd.DataFrame(mapping).to_csv(out / 'tables/duplicate_mapping.csv', index=False)
    data = normalized.loc[~duplicate].copy()
    data.insert(0, 'source_csv_line', data.index + 2)
    data = data.reset_index(drop=True)
    data.insert(0, 'record_id', [f'R{i+1:04d}' for i in range(len(data))])
    # A conservative similarity group, NOT a patient ID. Use original laboratory
    # values, including ambiguous units, to avoid grouping by derived/imputed values.
    signatures = data[LABS].apply(lambda r: json.dumps(r.tolist(), separators=(',', ':')), axis=1)
    data.insert(1, 'lab_profile_group', signatures.map(lambda x: 'L' + hashlib.sha256(x.encode()).hexdigest()[:12]))
    conflicts = data.groupby('lab_profile_group')['mortality'].agg(['size', 'nunique', 'sum'])
    conflicts.columns = ['deduplicated_rows', 'distinct_outcome_values', 'outcome_1_count']
    conflicts.to_csv(out / 'tables/lab_profile_groups.csv')
    data.to_csv(out / 'data/cleaned_unique.csv', index=False)
    dictionary = []
    for old, col in rename.items():
        role = 'continuous' if col in CONTINUOUS else 'categorical' if col in CATEGORICAL else 'held_aside'
        dictionary.append({'original_column': old, 'column': col, 'role': role,
                           'dtype': str(data[col].dtype), 'unique_values': int(data[col].nunique()),
                           'missing': int(data[col].isna().sum()), 'note': EXCLUDED.get(col, 'Coding/units require source documentation.')})
    pd.DataFrame(dictionary).to_csv(out / 'tables/data_dictionary.csv', index=False)
    flags = []
    for _, r in data.iterrows():
        lo, hi = map(int, str(r.age_group).split('-'))
        checks = [
            ('age_group', not lo <= r.age <= hi, 'Age does not match supplied age group; original retained.'),
            ('neutrophil', r.neutrophil > 1, 'Value >1 among predominantly fractional values; ambiguous scale.'),
            ('s_cr', r.s_cr > 10, 'High recorded value; unit/source verification needed; value retained.'),
            ('b_urea', r.b_urea > 200 or r.b_urea < 3, 'Extreme recorded value; unit/source verification needed; value retained.')]
        for col, condition, reason in checks:
            if condition:
                flags.append({'record_id': r.record_id, 'source_csv_line': int(r.source_csv_line),
                              'column': col, 'value': r[col], 'reason': reason})
    pd.DataFrame(flags, columns=['record_id', 'source_csv_line', 'column', 'value', 'reason']).to_csv(out / 'tables/review_flags.csv', index=False)
    # Descriptive scale transformation uses all unique records for exploration only.
    # This artifact must never be reused to score a held-out predictive test set.
    preprocessing = make_preprocessor()
    features = preprocessing.fit_transform(data)
    feature_names = preprocessing.get_feature_names_out()
    transformed = pd.DataFrame(features, columns=feature_names)
    transformed.insert(0, 'lab_profile_group', data.lab_profile_group)
    transformed.insert(0, 'record_id', data.record_id)
    transformed.to_csv(out / 'data/exploratory_standardized_encoded.csv', index=False)
    robust = Pipeline([('impute', SimpleImputer(strategy='median')), ('scale', RobustScaler())])
    robust_values = robust.fit_transform(data[CONTINUOUS])
    robust_frame = pd.DataFrame(robust_values, columns=CONTINUOUS)
    robust_frame.insert(0, 'record_id', data.record_id)
    robust_frame.to_csv(out / 'data/exploratory_robust_numeric.csv', index=False)
    joblib.dump(preprocessing, out / 'artifacts/exploratory_preprocessor_DO_NOT_USE_FOR_MODEL_TEST.joblib')
    joblib.dump(make_preprocessor(), out / 'artifacts/unfitted_preprocessor_for_future_training.joblib')
    data[CONTINUOUS].describe().T.to_csv(out / 'tables/numeric_summary.csv')
    frequencies = []
    for c in CATEGORICAL:
        for value, n in data[c].value_counts(dropna=False).items():
            frequencies.append({'column': c, 'value': str(value), 'count': int(n), 'percent': 100 * n / len(data)})
    pd.DataFrame(frequencies).to_csv(out / 'tables/categorical_frequencies.csv', index=False)
    outlier_rows = []
    for c in CONTINUOUS:
        q1, q3 = data[c].quantile([.25, .75]); iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        for _, r in data.loc[(data[c] < lower) | (data[c] > upper)].iterrows():
            outlier_rows.append({'record_id': r.record_id, 'column': c, 'value': r[c],
                                 'iqr_lower': lower, 'iqr_upper': upper})
    pd.DataFrame(outlier_rows).to_csv(out / 'tables/iqr_flags_not_deleted.csv', index=False)
    # Primary correlations use equal weight per observed lab profile, avoiding
    # demographic repetitions of the same laboratory vector as extra evidence.
    lab_cols = [c for c in CONTINUOUS if c in LABS]
    profiles = data.drop_duplicates('lab_profile_group').copy()
    corr = profiles[lab_cols].corr(method='spearman')
    corr.to_csv(out / 'tables/lab_profile_spearman.csv')
    pairs = [{'feature_a': a, 'feature_b': b, 'spearman_r': float(corr.loc[a, b])}
             for i, a in enumerate(lab_cols) for b in lab_cols[i+1:]]
    pairs = pd.DataFrame(pairs).sort_values('spearman_r', key=lambda x: x.abs(), ascending=False)
    pairs.to_csv(out / 'tables/correlation_pairs.csv', index=False)
    # Outcome is used solely in a transparent descriptive table, not selection.
    outcome = pd.DataFrame({'version': ['raw', 'unique_rows'],
                            'rows': [len(raw), len(data)],
                            'recorded_0': [int((raw.mortality == 0).sum()), int((data.mortality == 0).sum())],
                            'recorded_1': [int((raw.mortality == 1).sum()), int((data.mortality == 1).sum())]})
    outcome['recorded_1_percent'] = 100 * outcome.recorded_1 / outcome.rows
    outcome.to_csv(out / 'tables/outcome_descriptive_only.csv', index=False)
    # Clustering excludes demographics, outcomes, treatment, follow-up, and codes.
    # Using unique lab profiles makes this an exploration of lab vectors, not patients.
    lab_pipeline = Pipeline([('impute', SimpleImputer(strategy='median')), ('scale', RobustScaler())])
    lab_x = lab_pipeline.fit_transform(profiles[lab_cols])
    trials = []
    for scale_name, values in [('robust', lab_x), ('standard', StandardScaler().fit_transform(profiles[lab_cols]))]:
        for k in range(2, 7):
            model = KMeans(n_clusters=k, n_init=30, random_state=42).fit(values)
            score = silhouette_score(values, model.labels_)
            other = KMeans(n_clusters=k, n_init=30, random_state=7).fit(values)
            trials.append({'scaler': scale_name, 'k': k, 'silhouette': float(score),
                           'seed_agreement_ari': float(adjusted_rand_score(model.labels_, other.labels_)),
                           'smallest_cluster': int(np.bincount(model.labels_).min())})
    trial_df = pd.DataFrame(trials)
    trial_df.to_csv(out / 'tables/cluster_comparison.csv', index=False)
    # Reject singleton-only wins; silhouette is an exploratory diagnostic, not validation.
    candidates = trial_df[trial_df.smallest_cluster >= 3]
    if candidates.empty:
        raise ValueError('No non-degenerate exploratory clustering; do not force a cluster solution.')
    else:
        selected = candidates.loc[candidates.silhouette.idxmax()]
        chosen_k = int(selected['k'])
        chosen_scaler = str(selected['scaler'])
    if chosen_scaler == 'standard':
        lab_pipeline = Pipeline([('impute', SimpleImputer(strategy='median')), ('scale', StandardScaler())])
        lab_x = lab_pipeline.fit_transform(profiles[lab_cols])
    km = KMeans(n_clusters=chosen_k, n_init=30, random_state=42).fit(lab_x)
    pca = PCA(n_components=2).fit(lab_x)
    points = pca.transform(lab_x)
    assignments = profiles[['lab_profile_group']].reset_index(drop=True)
    assignments['cluster'] = km.labels_ + 1
    assignments['pc1'] = points[:, 0]; assignments['pc2'] = points[:, 1]
    assignments.to_csv(out / 'data/exploratory_lab_profile_clusters.csv', index=False)
    profile_medians = profiles[lab_cols].reset_index(drop=True).groupby(assignments.cluster).median()
    profile_medians.to_csv(out / 'tables/cluster_lab_medians.csv')
    membership = data[['record_id', 'lab_profile_group']].merge(assignments[['lab_profile_group', 'cluster']], on='lab_profile_group', validate='many_to_one')
    membership.to_csv(out / 'data/record_cluster_membership.csv', index=False)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].bar(['Raw rows', 'Unique rows', 'Unique lab profiles'], [len(raw), len(data), len(profiles)], color=['#6984a6', '#1d817b', '#d2a15b'])
    axes[0].set_title('Repetition and effective information')
    for row in outcome.itertuples():
        axes[1].bar(row.version, row.recorded_1_percent, color='#1d817b')
    axes[1].set_ylabel('Recorded outcome = 1 (%)'); axes[1].set_title('Deduplication changes proportions')
    fig.tight_layout(); fig.savefig(out / 'figures/data_overview.png', dpi=170); plt.close(fig)
    fig, ax = plt.subplots(figsize=(11, 9))
    im = ax.imshow(corr, vmin=-1, vmax=1, cmap='RdBu_r')
    ax.set_xticks(range(len(lab_cols)), lab_cols, rotation=90)
    ax.set_yticks(range(len(lab_cols)), lab_cols)
    ax.set_title(f'Spearman correlation: {len(profiles)} unique laboratory profiles')
    fig.colorbar(im, ax=ax, shrink=.7); fig.tight_layout()
    fig.savefig(out / 'figures/lab_correlation.png', dpi=170); plt.close(fig)
    fig, ax = plt.subplots(figsize=(8, 5))
    for cluster in sorted(assignments.cluster.unique()):
        mask = assignments.cluster == cluster
        ax.scatter(points[mask, 0], points[mask, 1], label=f'Cluster {cluster} (n={mask.sum()})', s=65)
    ax.set_xlabel(f'PC1 ({pca.explained_variance_ratio_[0]:.1%})')
    ax.set_ylabel(f'PC2 ({pca.explained_variance_ratio_[1]:.1%})')
    ax.set_title('Exploratory laboratory profiles; no clinical cluster labels')
    ax.legend(); fig.tight_layout(); fig.savefig(out / 'figures/lab_clusters.png', dpi=170); plt.close(fig)
    family_agreement = bool(((data.family_history == 'YES').astype(int) == data.f_history).all())
    summary = {
        'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
        'raw_rows': len(raw), 'source_columns': len(raw.columns),
        'raw_missing_cells': int(raw.isna().sum().sum()),
        'exact_duplicate_rows_removed': exact_removed,
        'duplicates_after_text_cleanup_removed': int(duplicate.sum()),
        'unique_rows': len(data), 'unique_lab_profiles': len(profiles),
        'lab_groups_with_conflicting_recorded_outcomes': int((conflicts.distinct_outcome_values > 1).sum()),
        'family_history_alias_verified': family_agreement,
        'continuous_features_transformed': len(CONTINUOUS),
        'categorical_features_encoded': len(CATEGORICAL),
        'encoded_dimensions': len(feature_names), 'chosen_exploratory_k': chosen_k,
        'chosen_exploratory_scaler': chosen_scaler,
        'chosen_exploratory_silhouette': float(selected['silhouette']),
        'cluster_sizes_lab_profiles': {str(k): int(v) for k, v in assignments.cluster.value_counts().items()},
        'pca_two_component_variance': float(pca.explained_variance_ratio_.sum()),
        'model_target': None, 'train_test_split': None,
        'status': 'Exploration only; full-data fitted transformations are not valid for predictive evaluation.',
        'versions': {'python': platform.python_version(), 'pandas': pd.__version__, 'numpy': np.__version__,
                     'scikit-learn': sklearn.__version__, 'scipy': scipy.__version__, 'matplotlib': matplotlib.__version__}}
    write_json(out / 'summary.json', summary)
    write_json(out / 'artifacts/feature_policy.json', {'continuous': CONTINUOUS, 'categorical': CATEGORICAL, 'held_aside': EXCLUDED})
    write_report(out, summary, outcome, pairs, trial_df, flags, assignments, profile_medians)
    # Integrity checks for meaningful failure modes.
    assert len(data) + duplicate.sum() == len(raw)
    assert not data[list(rename.values())].duplicated().any()
    assert np.isfinite(features).all() and np.isfinite(robust_values).all()
    assert not any(c in CONTINUOUS + CATEGORICAL for c in ['mortality', 'follow_up', 'sk_react', 'reaction'])
    assert len(membership) == len(data) and membership.cluster.notna().all()
    assert len(assignments) == data.lab_profile_group.nunique()
    assert all(not x.startswith(('numeric__mortality', 'numeric__follow_up')) for x in feature_names)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
