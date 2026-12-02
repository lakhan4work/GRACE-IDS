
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

DAYS = [
    "Thursday-WorkingHours.pcap_lycos.csv",
    "Friday-WorkingHours.pcap_lycos.csv"
]

for filename in DAYS:

    print("\n", "=" * 65)
    print(filename)
    print("=" * 65)

    original = pd.read_csv(
        ORIGINAL / filename,
        dtype=str,
        keep_default_na=False
    )

    labelled = pd.read_csv(
        LABELLED / filename,
        dtype=str,
        keep_default_na=False
    )

    features = [
        c for c in original.columns
        if c.lower() not in ["label", "flow_id"]
    ]

    for i in range(3):

        row = original.iloc[i]

        candidates = labelled[
            labelled["flow_id"] == row["flow_id"]
        ]

        if candidates.empty:
            print("No matching flow ID:", row["flow_id"])
            continue

        candidate = candidates.iloc[0]

        differences = [
            col for col in features
            if row[col] != candidate[col]
        ]

        print("\nFlow ID:", row["flow_id"])
        print("Original label:", row["label"])
        print("Labelled label:", candidate["label"])
        print("Different features:", len(differences))

        for col in differences[:8]:

            print(
                f"{col}: "
                f"Original={row[col]} | "
                f"Labelled={candidate[col]}"
            )

print("\nComparison completed.")
