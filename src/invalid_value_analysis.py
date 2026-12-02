
from pathlib import Path
import pandas as pd
import numpy as np

DATA_DIR = Path(
    r"C:\Users\Asus\Downloads\lycos-ids2017-master"
    r"\lycos-ids2017\lycos-ids2017"
)

OUTPUT = Path.home() / "Desktop" / "GRACE-IDS" / "results"
OUTPUT.mkdir(parents=True, exist_ok=True)

files = list(DATA_DIR.glob("*.csv"))

report = []

for file in files:

    df = pd.read_csv(file, low_memory=False)

    report.append(f"\n{'='*60}")
    report.append(file.name)
    report.append(f"{'='*60}")

    features = df.drop(columns=["label"], errors="ignore")

    numeric = features.select_dtypes(include=np.number)

    for col in numeric.columns:

        negative_count = (numeric[col] < 0).sum()

        minus_one_count = (numeric[col] == -1).sum()

        if negative_count > 0:

            report.append(
                f"{col}: Negative={negative_count}, "
                f"Minus one={minus_one_count}, "
                f"Minimum={numeric[col].min()}"
            )

    # Check identifier columns
    for col in ["flow_id", "src_addr", "dst_addr"]:

        if col in df.columns:

            report.append(
                f"{col}: Unique values = "
                f"{df[col].nunique():,}"
            )

output = OUTPUT / "invalid_value_report.txt"

output.write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("Invalid value analysis completed.")
print("Report saved:", output)

