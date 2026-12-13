# Dataset acquisition and provenance

Download the CSV from the source resource:

- [Open Data Pakistan resource](https://opendata.com.pk/dataset/the-heart-failure-prediction-pakistan/resource/cfb87734-bf91-4138-b48a-50fb68b1e2ce)
- [Dataset metadata](https://opendata.com.pk/dataset/the-heart-failure-prediction-pakistan)
- [Kaggle source attributed by the metadata](https://www.kaggle.com/datasets/asgharalikhan/mortality-rate-heart-patient-pakistan-hospital)

Save the unmodified CSV as:

```text
data/raw/the-heart-failure-prediction-pakistan.csv
```

The analyzed file has **368 data rows and 60 columns**. Its SHA256 is:

```text
5e93fd0d621574492a1a65969233bd21de1f343bbabf12d48e2590c6ec47c0a0
```

On PowerShell, verify it with:

```powershell
Get-FileHash data/raw/the-heart-failure-prediction-pakistan.csv -Algorithm SHA256
```

A source download with different bytes may still contain equivalent data, but
the published findings refer specifically to the checksum above. Review changes
before comparing results. The pipeline records each input checksum in its output.

Raw data, generated row-level data, and serialized preprocessors are excluded from
Git by default. The public source metadata did not provide a dataset license at
the time of this analysis. The project's MIT license applies to project code,
not to third-party data.

Column names and types are available at the source, but several units, category
meanings, recording times, and the follow-up horizon need clarification.
