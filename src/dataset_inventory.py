
from pathlib import Path
import pandas as pd
import numpy as np

# Original LYCOS repository
LYCOS = Path(
    r"C:\Users\Asus\Downloads\lycos-ids2017-master\lycos-ids2017"
)

# GRACE-IDS project
PROJECT = Path.home() / "Desktop" / "GRACE-IDS"

INPUT_DIR = LYCOS / "pcap_lycos"
LABELLED_DIR = LYCOS / "lycos-ids2017"
REPORT_DIR = PROJECT / "results"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

REPORT_FILE = REPORT_DIR / "dataset_inventory.txt"


def inspect_csv(file_path):

    print(f"\nInspecting: {file_path.name}")

    header = pd.read_csv(
        file_path,
        nrows=0,
        encoding="ISO-8859-1"
    )

    columns = list(header.columns)

    total_rows = 0
    missing = {}
    infinite = {}
    labels = {}

    for chunk in pd.read_csv(
        file_path,
        encoding="ISO-8859-1",
        low_memory=False,
        chunksize=100000
    ):

        total_rows += len(chunk)

        # Missing values
        for col, count in chunk.isna().sum().items():
            missing[col] = missing.get(col, 0) + int(count)

        # Infinite values
        numeric = chunk.select_dtypes(include="number")

        if not numeric.empty:
            for col, count in np.isinf(numeric).sum().items():
                infinite[col] = (
                    infinite.get(col, 0) + int(count)
                )

        # Label distribution
        if "label" in chunk.columns:
            counts = chunk["label"].value_counts(dropna=False)

            for label, count in counts.items():
                key = str(label)
                labels[key] = labels.get(key, 0) + int(count)

    return {
        "rows": total_rows,
        "columns": columns,
        "missing": missing,
        "infinite": infinite,
        "labels": labels
    }


def main():

    report = []

    folders = {
        "ORIGINAL INPUT CSV": INPUT_DIR,
        "LABELLED OUTPUT CSV": LABELLED_DIR
    }

    for folder_name, folder_path in folders.items():

        report.append("\n" + "=" * 65)
        report.append(folder_name)
        report.append("=" * 65)

        if not folder_path.exists():
            report.append(f"Folder not found: {folder_path}")
            continue

        files = sorted(folder_path.glob("*.csv"))

        if not files:
            report.append("No CSV files found.")
            continue

        for file in files:

            result = inspect_csv(file)

            report.append(f"\nFILE: {file.name}")
            report.append(f"Rows: {result['rows']}")
            report.append(
                f"Number of columns: {len(result['columns'])}"
            )

            report.append("\nCOLUMNS:")
            report.extend(result["columns"])

            report.append("\nMISSING VALUES:")
            found_missing = False

            for col, count in result["missing"].items():
                if count > 0:
                    report.append(f"{col}: {count}")
                    found_missing = True

            if not found_missing:
                report.append("No missing values found.")

            report.append("\nINFINITE VALUES:")
            found_inf = False

            for col, count in result["infinite"].items():
                if count > 0:
                    report.append(f"{col}: {count}")
                    found_inf = True

            if not found_inf:
                report.append("No infinite values found.")

            report.append("\nLABEL DISTRIBUTION:")

            if result["labels"]:
                for label, count in result["labels"].items():
                    report.append(f"{label}: {count}")
            else:
                report.append("No label column found.")

    REPORT_FILE.write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    print("\n" + "=" * 50)
    print("DATASET INVENTORY COMPLETED")
    print(f"Report: {REPORT_FILE}")
    print("=" * 50)


if __name__ == "__main__":
    main()
