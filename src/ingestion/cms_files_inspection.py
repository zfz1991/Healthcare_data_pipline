# Checks basic information of the files
# Make sure all files contain beneficiary ID


import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/raw/cms_claims")

def inspect_file(file_path: Path):
    f = open("data/processed/inspection_res.txt", "a")
    print("=" * 100, file=f)
    print(f"FILE: {file_path.name}", file=f)

    # CMS synthetic RIF files are pipe-delimited
    df = pd.read_csv(file_path, sep="|", low_memory=False)

    print(f"Rows: {len(df):,}", file=f)
    print(f"Columns: {len(df.columns)}", file=f)
    # print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB", file=f)

    print("\nCOLUMN NAMES:", file=f)
    for col in df.columns:
        print(f"  - {col}", file=f)

    print("\nBENE_ID present:", "BENE_ID" in df.columns, file=f)

    date_columns = [
        col for col in df.columns
        if "DT" in col.upper() or "DATE" in col.upper()
    ]

    diagnosis_columns = [
        col for col in df.columns
        if "DGNS" in col.upper()
        or "DIAG" in col.upper()
        or "ICD" in col.upper()
    ]

    print("\nPOSSIBLE DATE COLUMNS:", file=f)
    for col in date_columns:
        print(f"  - {col}", file=f)

    print("\nPOSSIBLE DIAGNOSIS COLUMNS:", file=f)
    for col in diagnosis_columns:
        print(f"  - {col}", file=f)

    # print("\nFIRST 3 ROWS:")
    # print(df.head(3))

    print(file=f)
    f.close()


def main():
    files = sorted(DATA_DIR.glob("*.csv"))
    with open("data/processed/inspection_res.txt", "w") as f:
        print(f"Found {len(files)} CMS files.\n", file=f)

    for file_path in files:
        inspect_file(file_path)


if __name__ == "__main__":
    main()