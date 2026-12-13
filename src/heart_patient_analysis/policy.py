"""Explicit feature roles for exploratory analysis."""

LABS = ['bgr', 'b_urea', 's_cr', 's_sodium', 's_potassium', 's_chloride',
        'c_p_k', 'ck_mb', 'esr', 'wbc', 'rbc', 'hemoglobin', 'p_c_v', 'm_c_v',
        'm_c_h', 'm_c_h_c', 'platelet_count', 'neutrophil', 'lympho', 'monocyte', 'eosino']
CONTINUOUS = ['age'] + [c for c in LABS if c not in ['m_c_h_c', 'neutrophil']] + [
    'trestbps', 'chol', 'thalach', 'oldpeak']
CATEGORICAL = ['gender', 'locality', 'marital_status', 'life_style', 'sleep',
    'category', 'depression', 'hyperlipi', 'smoking', 'family_history', 'diabetes',
    'htn', 'allergies', 'cp', 'fbs', 'restecg', 'exang', 'slope', 'ca', 'thal']
EXCLUDED = {
    'age_group': 'Redundant age bin; contains an age/bin mismatch.',
    'f_history': 'Exact duplicate encoding of family_history.',
    'bp': 'Ambiguous notation such as 100.6 and 190.11; not interpreted as decimal pressure.',
    'm_c_h_c': 'Unit/scaling undocumented; retained in cleaned data, excluded from transforms.',
    'neutrophil': 'Mixed scales (fractions and 83); no speculative unit conversion.',
    'others': 'Unstructured history text; retained for a later text analysis.',
    'co': 'Unstructured symptom text; retained for a later text analysis.',
    'diagnosis': 'Unstructured diagnosis text and uncertain measurement time.',
    'thrombolysis': 'Treatment variable; held aside pending prediction-time definition.',
    'hypersensitivity': 'Timing and meaning require confirmation.',
    'num': 'Coded clinical label; meaning requires confirmation.',
    'sk': 'Treatment variable; meaning/timing require confirmation.',
    'sk_react': 'Treatment reaction; potentially post-treatment.',
    'reaction': 'Treatment reaction; potentially post-treatment.',
    'mortality': 'Outcome; never used in unsupervised transforms or clustering.',
    'follow_up': 'Follow-up variable; time unit, horizon and censoring undocumented.'}

