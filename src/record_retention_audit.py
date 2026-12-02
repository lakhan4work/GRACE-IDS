
from pathlib import Path
from collections import Counter
import pandas as pd

PROJECT = Path.home() / "Desktop" / "GRACE-IDS"

LYCOS = Path(
    r"C:\Users\Asus\Downloads\lycos-ids2017-master\lycos-ids2017"
)

INPUT_DIR = LYCOS / "pcap_lycos"
OUTPUT_DIR = LYCOS / "lycos-ids2017"

REPORT_DIR = PROJECT / "results"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

REPORT_FILE = REPORT_DIR / "record_retention_audit.txt"

FILES = [
    "Monday-WorkingHours.pcap_lycos.csv",
    "Tuesday-WorkingHours.pcap_lycos.csv",
    "Wednesday-WorkingHours.pcap_lycos.csv",
    "Thursday-WorkingHours.pcap_lycos.csv",
    "Friday-WorkingHours.pcap_lycos.csv"
]


def collect_records(file_path):

    ids = Counter()
    labels = Counter()
    total = 0

    for chunk in pd.read_csv(
        file_path,
        usecols=["flow_id", "label"],
        encoding="ISO-8859-1",
        chunksize=100000,
        low_memory=False
    ):

        total += len(chunk)

        flow_ids = (
            chunk["flow_id"]
            .astype("string")
            .fillna("<NULL>")
        )

        ids.update(flow_ids.tolist())

        label_counts = chunk["label"].value_counts(
            dropna=False
        )

        for label, count in label_counts.items():
            labels[str(label)] += int(count)

    return ids, labels, total


def audit_file(filename):

    original = INPUT_DIR / filename
    labelled = OUTPUT_DIR / filename

    original_ids, original_labels, original_rows = (
        collect_records(original)
    )

    labelled_ids, labelled_labels, labelled_rows = (
        collect_records(labelled)
    )

    removed = original_ids - labelled_ids
    unexpected = labelled_ids - original_ids

    original_duplicates = (
        original_rows - len(original_ids)
    )

    labelled_duplicates = (
        labelled_rows - len(labelled_ids)
    )

    result = []

    result.append(f"\nFILE: {filename}")
    result.append("-" * 55)

    result.append(f"Original rows: {original_rows}")
    result.append(f"Labelled rows: {labelled_rows}")

    result.append(
        f"Removed flow occurrences: {sum(removed.values())}"
    )

    result.append(
        f"Unexpected labelled occurrences: {sum(unexpected.values())}"
    )

    result.append(
        f"Original duplicate flow-ID occurrences: {original_duplicates}"
    )

    result.append(
        f"Labelled duplicate flow-ID occurrences: {labelled_duplicates}"
    )

    result.append("\nOriginal labels:")
    result.extend(
        f"{label}: {count}"
        for label, count in original_labels.items()
    )

    result.append("\nFinal labels:")
    result.extend(
        f"{label}: {count}"
        for label, count in labelled_labels.items()
    )

    result.append("\nSample removed flow IDs:")

    samples = list(removed.keys())[:10]

    if samples:
        result.extend(str(item) for item in samples)
    else:
        result.append("None")

    return result


def main():

    report = []

    for filename in FILES:

        report.extend(audit_file(filename))

    REPORT_FILE.write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    print("\nRECORD RETENTION AUDIT COMPLETED")
    print(f"Report saved at: {REPORT_FILE}")


if __name__ == "__main__":
    main()
