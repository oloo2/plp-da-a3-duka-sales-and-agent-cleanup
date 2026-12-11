import numpy as np
import pandas as pd


def clean_agent_data(txns: pd.DataFrame, agents: pd.DataFrame):
    """
    Audit, standardize, deduplicate, impute, flag outliers, and enrich
    mobile money agent transaction records against the agent register.

    Parameters
    ----------
    txns : pd.DataFrame
        Raw transaction records from agent_transactions.csv.
    agents : pd.DataFrame
        Master agent register from agents.csv.

    Returns
    -------
    clean_df : pd.DataFrame
        Cleaned and enriched transaction table with quality flags.
    log : list[str]
        Step-by-step audit trail of rules applied and row counts affected.
    """
    df = txns.copy()
    log = [f"0. Initial raw rows loaded: {len(df)}"]

    # 1. Uniqueness: Remove exact duplicate transaction IDs
    before_dedup = len(df)
    df = df.drop_duplicates(subset=["txn_id"], keep="first").reset_index(drop=True)
    dups_removed = before_dedup - len(df)
    log.append(f"1. Deduplication: Removed {dups_removed} duplicate txn_id rows ({len(df)} remaining).")

    # 2. Consistency: Standardize txn_type whitespace and casing ('Deposit' / 'Withdrawal')
    df["txn_type"] = df["txn_type"].astype(str).str.strip().str.title()
    valid_types = df["txn_type"].isin(["Deposit", "Withdrawal"]).all()
    log.append(f"2. Standardization: Cleaned txn_type whitespace & casing; only Deposit/Withdrawal present = {valid_types}.")

    # 3. Validity & Consistency: Parse mixed date formats ('YYYY-MM-DD' and 'YYYY/MM/DD') to ISO format
    df["txn_date"] = pd.to_datetime(df["txn_date"].astype(str).str.strip(), format="mixed")
    df["txn_date"] = df["txn_date"].dt.strftime("%Y-%m-%d")
    log.append("3. Date Standardization: Parsed mixed slash/hyphen dates into ISO YYYY-MM-DD format.")

    # 4. Validity & Completeness: Convert amount to numeric ('N/A' -> NaN) and impute median by txn_type
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["amount_imputed"] = df["amount"].isna()
    imputed_count = int(df["amount_imputed"].sum())
    df["amount"] = df["amount"].fillna(df.groupby("txn_type")["amount"].transform("median"))
    log.append(
        f"4. Missing Amount Imputation: Coerced 'N/A' and imputed {imputed_count} missing amounts "
        f"using median by txn_type (flagged in 'amount_imputed')."
    )

    # 5. Accuracy: Flag extreme statistical outliers via IQR rule without deleting legitimate records
    q1 = df["amount"].quantile(0.25)
    q3 = df["amount"].quantile(0.75)
    iqr = q3 - q1
    upper_bound = q3 + 3.0 * iqr
    df["is_outlier"] = df["amount"] > upper_bound
    outlier_count = int(df["is_outlier"].sum())
    log.append(
        f"5. Outlier Detection: Flagged {outlier_count} extreme high-value transactions "
        f"(amount > KES {upper_bound:,.2f}) in 'is_outlier' while preserving records for governance review."
    )

    # 6. Referential Integrity: Left-merge with agents register and handle unknown agents (AG099)
    pre_merge_rows = len(df)
    clean_df = df.merge(agents[["agent_id", "county", "onboarded"]], on="agent_id", how="left")
    unknown_agent_txns = int(clean_df["county"].isna().sum())
    clean_df["county"] = clean_df["county"].fillna("Unknown")
    log.append(
        f"6. Referential Merge: Left-joined {pre_merge_rows} transactions to {len(agents)} registered agents; "
        f"preserved all {len(clean_df)} rows and labeled {unknown_agent_txns} transactions from unregistered agent(s) as 'Unknown'."
    )

    return clean_df, log
