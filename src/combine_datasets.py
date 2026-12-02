
from pathlib import Path
import csv
from collections import Counter

# ==========================================
# GRACE-IDS: Dataset Combination
# ==========================================

# Project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Input and output directories
INPUT_DIR = PROJECT_DIR / "dataset" / "labelled"
OUTPUT_DIR = PROJECT_DIR / "dataset" / "combined"
REPORT_DIR = PROJECT_DIR / "results"

# Create output directories if required
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Five labelled daily datasets
DATASETS = {
    "Monday": "Monday-WorkingHours.pcap_lycos.csv",
    "Tuesday": "Tuesday-WorkingHours.pcap_lycos.csv",
    "Wednesday": "Wednesday-WorkingHours.pcap_lycos.csv",
    "Thursday": "Thursday-WorkingHours.pcap_lycos.csv",
    "Friday": "Friday-WorkingHours.pcap_lycos.csv"
}

OUTPUT_FILE = OUTPUT_DIR / "lycos_combined_raw.csv"
REPORT_FILE = REPORT_DIR / "combination_report.txt"

EXPECTED_ROWS = {
    "Monday": 367181,
    "Tuesday": 319637,
    "Wednesday": 495237,
    "Thursday": 112481,
    "Friday": 542962
}


def main():

    print("=" * 60)
    print("GRACE-IDS DATASET COMBINATION")
    print("=" * 60)

    # Step 1: Verify that all five files exist
    for day, filename in DATASETS.items():

        file_path = INPUT_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"Missing dataset: {file_path}"
            )

    print("\nAll five input files found.")

    # Step 2: Verify column consistency before combining
    reference_header = None

    for day, filename in DATASETS.items():

        file_path = INPUT_DIR / filename

        with open(
            file_path,
            "r",
            newline="",
            encoding="ISO-8859-1"
        ) as file:

            reader = csv.reader(file)
            header = next(reader)

        if reference_header is None:
            reference_header = header

        elif header != reference_header:
            raise ValueError(
                f"Column mismatch detected in {filename}"
            )

        print(f"{day}: {len(header)} columns verified.")

    if "capture_day" in reference_header:
        raise ValueError(
            "capture_day already exists in the input data."
        )

    if "label" not in reference_header:
        raise ValueError("Target column 'label' not found.")

    print("\nAll input columns are consistent.")

    # Step 3: Prepare output header
    output_header = reference_header + ["capture_day"]

    total_rows = 0
    daily_counts = {}
    class_counts = Counter()

    # Step 4: Combine datasets one at a time
    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as output:

        writer = csv.writer(output)
        writer.writerow(output_header)

        for day, filename in DATASETS.items():

            file_path = INPUT_DIR / filename

            print(f"\nProcessing {day} dataset...")

            day_rows = 0

            with open(
                file_path,
                "r",
                newline="",
                encoding="ISO-8859-1"
            ) as source:

                reader = csv.reader(source)

                header = next(reader)

                for row in reader:

                    if len(row) != len(reference_header):
                        raise ValueError(
                            f"Invalid row length in {filename}, "
                            f"row {day_rows + 2}"
                        )

                    # Append source-day information
                    row.append(day)

                    writer.writerow(row)

                    # Count records and labels
                    label = row[len(reference_header) - 1]

                    class_counts[label] += 1

                    day_rows += 1
                    total_rows += 1

            daily_counts[day] = day_rows

            print(f"{day}: {day_rows:,} records processed.")

    # Step 5: Verify record counts
    verification_passed = True

    for day, expected in EXPECTED_ROWS.items():

        actual = daily_counts[day]

        if actual != expected:
            verification_passed = False

            print(
                f"WARNING: {day} expected {expected:,}, "
                f"found {actual:,}"
            )

    expected_total = sum(EXPECTED_ROWS.values())

    if total_rows != expected_total:
        verification_passed = False

    # Step 6: Generate combination report
    with open(
        REPORT_FILE,
        "w",
        encoding="utf-8"
    ) as report:

        report.write("GRACE-IDS DATASET COMBINATION REPORT\n")
        report.write("=" * 50 + "\n\n")

        report.write("DAILY RECORD COUNTS\n")

        for day, count in daily_counts.items():
            report.write(f"{day}: {count:,}\n")

        report.write(f"\nExpected total: {expected_total:,}\n")
        report.write(f"Actual total: {total_rows:,}\n")

        report.write("\nCLASS DISTRIBUTION\n")

        for label, count in sorted(class_counts.items()):
            report.write(f"{label}: {count:,}\n")

        report.write("\nCOLUMN INFORMATION\n")
        report.write(f"Original columns: {len(reference_header)}\n")
        report.write(f"Final columns: {len(output_header)}\n")

        report.write("\nRECORD COUNT VERIFICATION\n")
        report.write(
            f"Status: {'PASSED' if verification_passed else 'FAILED'}\n"
        )

    # Step 7: Display final results
    print("\n" + "=" * 60)
    print("COMBINATION COMPLETED")
    print("=" * 60)

    print(f"Total records: {total_rows:,}")
    print(f"Original columns: {len(reference_header)}")
    print(f"Final columns: {len(output_header)}")

    print(f"\nCombined dataset: {OUTPUT_FILE}")
    print(f"Combination report: {REPORT_FILE}")

    if verification_passed:
        print("\nRECORD COUNT VERIFICATION: PASSED")
    else:
        print("\nRECORD COUNT VERIFICATION: FAILED")
        print("Investigate the differences before proceeding.")


if __name__ == "__main__":
    main()
