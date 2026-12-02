
from pathlib import Path
import pandas as pd

ORIGINAL = Path(
    r"C:\Users\Asus\Downloads\lycos-ids2017-master"
    r"\lycos-ids2017\pcap_lycos"
)

LABELLED = Path(
    r"C:\Users\Asus\Downloads\lycos-ids2017-master"
    r"\lycos-ids2017\lycos-ids2017"
)

RESULTS = Path.home() / "Desktop" / "GRACE-IDS" / "results"

DAYS = [
    "Thursday-WorkingHours.pcap_lycos.csv",
    "Friday-WorkingHours.pcap_lycos.csv"
]


def canonicalize(df, columns):

    result = df[columns].copy()

    for col in columns:

        numeric = pd.to_numeric(
            result[col],
            errors="coerce"
        )

        non_empty = result[col].astype(str).str.strip().ne("")

        if numeric[non_empty].notna().all():
            result[col] = numeric.astype("float64")
        else:
            result[col] = result[col].astype(str).str.strip()

    return result


for filename in DAYS:

    print("\n", "=" * 55)
    print(filename)

    original = pd.read_csv(
        ORIGINAL / filename,
        keep_default_na=False,
        low_memory=False
    )

    labelled = pd.read_csv(
        LABELLED / filename,
        keep_default_na=False,
        low_memory=False
    )

    columns = [
        c for c in original.columns
        if c.lower() != "label"
    ]

    a = canonicalize(original, columns)
    b = canonicalize(labelled, columns)

    hash_a = pd.util.hash_pandas_object(a, index=False)
    hash_b = pd.util.hash_pandas_object(b, index=False)

    counts_b = hash_b.value_counts()

    available = (
        hash_a.map(counts_b)
        .fillna(0)
        .astype("int64")
    )

    occurrence = hash_a.groupby(hash_a).cumcount()

    missing = (
        occurrence >= available.to_numpy()
    )

    print("Original:", len(original))
    print("Labelled:", len(labelled))
    print("Feature columns compared:", len(columns))
    print("Missing records:", int(missing.sum()))
    print("Expected difference:", len(original) - len(labelled))

    print(
        "Reconciliation:",
        "PASS" if missing.sum() == len(original) - len(labelled)
        else "WARNING"
    )

    print(
        "Exact duplicate excess:",
        int(a.duplicated().sum())
    )

print("\nValidation finished.")
