
from pathlib import Path
import pandas as pd
import numpy as np

DATA_DIR = Path(
    r"C:\Users\Asus\Downloads\lycos-ids2017-master"
    r"\lycos-ids2017\lycos-ids2017"
)

OUTPUT_DIR = Path.home() / "Desktop" / "GRACE-IDS" / "results"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

files = list(DATA_DIR.glob("*.csv"))

report = []

for file in files:

    print(f"\nAnalyzing: {file.name}")

    df = pd.read_csv(file, low_memory=False)

    report.append("\n" + "=" * 60)
    report.append(f"FILE: {file.name}")
    report.append("=" * 60)

    report.append(f"Rows: {len(df)}")
    report.append(f"Columns: {len(df.columns)}")

    features = df.drop(columns=["label"], errors="ignore")

    # Missing values
    missing = features.isnull().sum()

    report.append(
        f"Total missing values: {missing.sum()}"
    )

    # Numeric conversion
    numeric = features.apply(
        pd.to_numeric, errors="coerce"
    )

    # Infinite values
    infinite = np.isinf(
        numeric.select_dtypes(include=np.number)
    ).sum().sum()

    report.append(
        f"Infinite values: {infinite}"
    )

    # Constant features
    constant = [
        col for col in features.columns
        if features[col].nunique(dropna=False) <= 1
    ]

    report.append(
        f"Constant features ({len(constant)}): {constant}"
    )

    # Data types
    report.append("\nDATA TYPES:")

    report.append(
        str(features.dtypes.value_counts().to_dict())
    )

    # Numerical summary
    report.append("\nNUMERICAL SUMMARY:")

    report.append(
        str(numeric.describe().round(3).to_string())
    )

    # Label distribution
    if "label" in df.columns:

        report.append("\nLABEL DISTRIBUTION:")

        report.append(
            str(df["label"].value_counts().to_dict())
        )

output = OUTPUT_DIR / "feature_quality_report.txt"

output.write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\nFeature analysis completed.")
print("Report saved:", output)
