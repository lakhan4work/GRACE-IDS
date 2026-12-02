
from pathlib import Path
import pandas as pd

DATA_DIR = Path(
    r"C:\Users\Asus\Downloads\lycos-ids2017-master"
    r"\lycos-ids2017\lycos-ids2017"
)

OUTPUT_DIR = Path(
    r"C:\Users\Asus\Desktop\GRACE-IDS\results"
)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

report = []

for file in sorted(DATA_DIR.glob("*.csv")):

    df = pd.read_csv(file, low_memory=False)

    report.append("\n" + "=" * 70)
    report.append(file.name)
    report.append("=" * 70)

    if "timestamp" not in df.columns:
        report.append("Timestamp column not found.")
        continue

    # Convert timestamps from microseconds to readable UTC dates
    timestamps = pd.to_datetime(
        df["timestamp"],
        unit="us",
        errors="coerce",
        utc=True
    )

    report.append(f"Total records: {len(df):,}")
    report.append(f"Invalid timestamps: {timestamps.isna().sum():,}")
    report.append(f"Earliest timestamp: {timestamps.min()}")
    report.append(f"Latest timestamp: {timestamps.max()}")

    temp = pd.DataFrame({
        "label": df["label"],
        "timestamp": timestamps
    }).dropna()

    report.append("\nClass-wise timestamp distribution:")

    summary = temp.groupby("label")["timestamp"].agg(
        ["count", "min", "max"]
    )

    report.append(summary.to_string())

output_file = OUTPUT_DIR / "temporal_distribution_report.txt"

output_file.write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("Temporal distribution audit completed.")
print("Report saved:", output_file)
