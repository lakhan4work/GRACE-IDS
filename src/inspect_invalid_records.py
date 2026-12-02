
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

    report.append(f"\n{'=' * 65}")
    report.append(file.name)
    report.append(f"{'=' * 65}")

    # Summarize affected records by label and protocol
    for feature, condition_name in [
        ("iat_min", "Negative values"),
        ("fwd_tcp_init_win_bytes", "Values equal to -1"),
        ("bwd_tcp_init_win_bytes", "Values equal to -1"),
    ]:
        if feature not in df.columns:
            continue

        if condition_name == "Negative values":
            affected = df[df[feature] < 0]
        else:
            affected = df[df[feature] == -1]

        report.append(
            f"\n{feature} — {condition_name}: "
            f"{len(affected):,} records"
        )

        group_columns = [
            col for col in ["label", "protocol"]
            if col in affected.columns
        ]

        if group_columns:
            report.append(
                affected.groupby(group_columns)
                .size()
                .to_string()
            )

        # Save a small sample for manual inspection
        context_columns = [
            col for col in [
                "label", "protocol", "timestamp",
                "flow_duration", "tot_fwd_pkts",
                "tot_bwd_pkts", feature
            ]
            if col in df.columns
        ]

        report.append("\nSample records:")
        report.append(
            affected[context_columns]
            .head(5)
            .to_string(index=False)
        )

output_file = OUTPUT_DIR / "invalid_record_inspection.txt"
output_file.write_text("\n".join(report), encoding="utf-8")

print("Inspection completed.")
print("Report saved:", output_file)
