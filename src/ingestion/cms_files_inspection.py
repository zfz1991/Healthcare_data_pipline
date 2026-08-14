import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/raw/cms_claims")

def inspect_file(file_path: Path):
    print("=" * 100)
    print(f"FILE: {file_path.name}")

    # CMS synthetic RIF files are pipe-delimited
    df = pd.read_csv(file_path, sep="|")

    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")

    # print("\nCOLUMN NAMES:")
    # for col in df.columns:
    #     print(f"  - {col}")

    print("\nBENE_ID present:", "BENE_ID" in df.columns)

    # date_columns = [
    #     col for col in df.columns
    #     if "DT" in col.upper() or "DATE" in col.upper()
    # ]

    # diagnosis_columns = [
    #     col for col in df.columns
    #     if "DGNS" in col.upper()
    #     or "DIAG" in col.upper()
    #     or "ICD" in col.upper()
    # ]

    # print("\nPOSSIBLE DATE COLUMNS:")
    # for col in date_columns:
    #     print(f"  - {col}")

    # print("\nPOSSIBLE DIAGNOSIS COLUMNS:")
    # for col in diagnosis_columns:
    #     print(f"  - {col}")

    # print("\nFIRST 3 ROWS:")
    # print(df.head(3))

    print()


def main():
    files = sorted(DATA_DIR.glob("*.csv"))

    print(f"Found {len(files)} CMS files.\n")

    for file_path in files:
        inspect_file(file_path)


if __name__ == "__main__":
    main()