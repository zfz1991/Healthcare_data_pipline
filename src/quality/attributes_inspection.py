from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "raw" / "cms_claims"


FILES = {
    "inpatient": {
        "filename": "inpatient.csv",
        "line_col": "CLM_LINE_NUM",
    },
    "outpatient": {
        "filename": "outpatient.csv",
        "line_col": "CLM_LINE_NUM",
    },
    "carrier": {
        "filename": "carrier.csv",
        "line_col": "LINE_NUM",
    },
}


def load_claim_file(filename: str) -> pd.DataFrame:
    path = DATA_DIR / filename

    print(f"\nLoading {filename} ...")

    return pd.read_csv(
        path,
        sep="|",
        low_memory=False,
    )


def check_primary_key(
    df: pd.DataFrame,
    dataset_name: str,
    line_col: str,
):
    # Check if (claim_id, claim_line_id) pairs are unique
    
    print("\n" + "=" * 100)
    print(f"{dataset_name.upper()} — PRIMARY KEY CHECK")
    print("=" * 100)

    # total_rows = len(df)
    unique_claims = df["CLM_ID"].nunique()

    # print(f"Total rows:            {total_rows:,}")
    print(f"Number of unique claims:         {unique_claims}")
    # print(f"Rows per claim:        {total_rows / unique_claims:.2f}")

    # duplicate_claim_ids = df["CLM_ID"].duplicated().sum()

    # print(f"Repeated CLM_ID rows:  {duplicate_claim_ids:,}")

    if line_col not in df.columns:
        print(f"WARNING: {line_col} not found.")
        return

    duplicate_line_keys = df.duplicated(
        subset=["CLM_ID", line_col]
    ).sum()

    print(
        f"Duplicate (CLM_ID, {line_col}) rows: "
        f"{duplicate_line_keys:,}"
    )

    print(
        f"Unique (CLM_ID, {line_col}) pairs: "
        f"{df[['CLM_ID', line_col]].drop_duplicates().shape[0]:,}"
    )

    if duplicate_line_keys == 0:
        print(
            f"\nCandidate primary key looks valid: "
            f"(CLM_ID, {line_col})"
        )
    else:
        print(
            "\nWARNING: claim + line number is not unique. "
            "Additional investigation is needed."
        )

        duplicates = (
            df[df.duplicated(["CLM_ID", line_col], keep=False)]
            .sort_values(["CLM_ID", line_col])
        )

        print("\nExample duplicate claim-line records:")
        print(duplicates.head(20))


def identify_claim_level_attr(
    df: pd.DataFrame,
    dataset_name: str,
    # line_col: str,
):

    # Identify potential claim level attributes, these can be isolated to a separate claim table
    
    print("\n" + "=" * 100)
    print(f"{dataset_name.upper()} — COLUMN CONSISTENCY WITHIN CLM_ID")
    print("=" * 100)

    results = []

    grouped = df.groupby("CLM_ID", dropna=False)

    for column in df.columns:

        if column == "CLM_ID":
            continue

        # Number of distinct values for this column within each claim.
        #
        # dropna=False means:
        #     value + NaN counts as two distinct states.
        #
        # This is useful because a field being populated on one line
        # but missing on another may indicate line-level variation.
        counts = grouped[column].nunique(dropna=False)

        max_values_per_claim = counts.max()

        # claims_with_multiple_values = (counts > 1).sum()

        # pct_claims_varying = (
        #     claims_with_multiple_values
        #     / len(counts)
        #     * 100
        # )

        if max_values_per_claim == 1:
            classification = "claim-level"
        else:
            classification = "line-level"

        results.append(
            {
                "column": column,
                # "max_values_per_claim": max_values_per_claim,
                # "claims_with_multiple_values": claims_with_multiple_values,
                # "pct_claims_varying": pct_claims_varying,
                "classification": classification,
            }
        )

    result_df = pd.DataFrame(results)

    # Put likely line-level fields near the top.
    # result_df["is_line_column"] = (
    #     result_df["column"] == line_col
    # )

    result_df = result_df.sort_values(['classification'])

    return result_df


def columns_of_interest(
    result_df: pd.DataFrame,
    dataset_name: str,
):

    # Check the classification of the columns of interest from the result of identify_claim_level_attr()
    # These are the attributes that will be integrated to the database

    interesting_patterns = [
        "BENE_ID",
        "CLM_FROM_DT",
        "CLM_THRU_DT",
        "CLM_ADMSN_DT",
        "CLM_PMT_AMT",
        "CLM_TOT_CHRG_AMT",
        "PRNCPAL_DGNS_CD",
        "ADMTG_DGNS_CD",
        "ICD_DGNS",
        "ICD_PRCDR",
        "PRCDR_DT",
        "HCPCS",
        "REV_CNTR",
        "LINE_",
        "CLM_LINE_NUM",
    ]

    mask = False

    for pattern in interesting_patterns:
        mask = (
            mask
            | result_df["column"]
            .str.contains(pattern, case=False, regex=False)
        )

    subset = result_df[mask].copy()

    print("\n" + "-" * 100)
    print(f"{dataset_name.upper()} — IMPORTANT FIELDS")
    print("-" * 100)

    print(subset)


# def show_variation_examples(
#     df: pd.DataFrame,
#     result_df: pd.DataFrame,
#     dataset_name: str,
#     line_col: str,
#     max_columns: int = 10,
# ):
#     varying = (
#         result_df[
#             result_df["classification"] == "varies within claim"
#         ]
#         .sort_values(
#             "pct_claims_varying",
#             ascending=False,
#         )
#         .head(max_columns)
#     )

#     print("\n" + "-" * 100)
#     print(f"{dataset_name.upper()} — EXAMPLES OF WITHIN-CLAIM VARIATION")
#     print("-" * 100)

#     for column in varying["column"]:

#         counts = (
#             df.groupby("CLM_ID")[column]
#             .nunique(dropna=False)
#         )

#         claims = counts[counts > 1]

#         if claims.empty:
#             continue

#         example_claim = claims.index[0]

#         cols_to_show = [
#             "CLM_ID",
#             line_col,
#             column,
#         ]

#         # Add dates if available because they help explain
#         # whether the varying value is associated with a line/service date.
#         for extra in [
#             "CLM_FROM_DT",
#             "CLM_THRU_DT",
#             "LINE_1ST_EXPNS_DT",
#             "LINE_LAST_EXPNS_DT",
#             "REV_CNTR_DT",
#             "HCPCS_CD",
#         ]:
#             if extra in df.columns and extra not in cols_to_show:
#                 cols_to_show.append(extra)

#         example = (
#             df[df["CLM_ID"] == example_claim]
#             [cols_to_show]
#             .sort_values(line_col)
#         )

#         print(f"\nColumn: {column}")
#         print(f"Example CLM_ID: {example_claim}")

#         print(
#             example.to_string(index=False)
#         )


def save_results(
    result_df: pd.DataFrame,
    dataset_name: str,
):
    output_dir = (
        PROJECT_ROOT
        / "data"
        / "processed"
        / "quality_reports"
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = (
        output_dir
        / f"{dataset_name}_claim_column_classification.csv"
    )

    result_df.to_csv(
        output_path,
        index=False,
    )

    print(f"\nSaved report to: {output_path}")


def profile_dataset(
    dataset_name: str,
    filename: str,
    line_col: str,
):
    df = load_claim_file(filename)

    check_primary_key(
        df,
        dataset_name,
        line_col,
    )

    result_df = identify_claim_level_attr(
        df,
        dataset_name,
        # line_col,
    )

    columns_of_interest(
        result_df,
        dataset_name,
    )

    # show_variation_examples(
    #     df,
    #     result_df,
    #     dataset_name,
    #     line_col,
    # )

    save_results(
        result_df,
        dataset_name,
    )

    del df


def main():
    for dataset_name, config in FILES.items():

        profile_dataset(
            dataset_name=dataset_name,
            filename=config["filename"],
            line_col=config["line_col"],
        )


if __name__ == "__main__":
    main()