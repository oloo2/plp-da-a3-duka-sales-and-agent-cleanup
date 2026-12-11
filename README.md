# Duka Electronics Sales Exploration & Mobile Money Agent Network Clean-Up

This repository contains two end-to-end data analysis deliverables built with Python (`pandas`, `numpy`) and spreadsheet verification tools:

1. **Engagement 1 (`duka_sales_exploration.ipynb`):** Half-year sales exploration (January–June 2026) across five Kenyan retail branches for Duka Electronics, paired with a spreadsheet verification workbook (`excel/duka_branch_summary.xlsx`) and a filtered high-value export (`outputs/premium_online_coast_capital.csv`).
2. **Engagement 2 (`cleaning_pipeline.py` & `agent_cleanup.ipynb`):** A six-dimension data quality audit, deterministic Python cleaning pipeline, referential integrity validation against the master agent register, operational summaries, and a data governance assessment under the **Kenya Data Protection Act (2019)**.

---

## Repository Structure

```text
plp-da-a3-duka-sales-and-agent-cleanup/
├── README.md
├── requirements.txt
├── generate_data.py
├── cleaning_pipeline.py
├── duka_sales_exploration.ipynb
├── agent_cleanup.ipynb
├── excel/
│   └── duka_branch_summary.xlsx
└── outputs/
    ├── premium_online_coast_capital.csv
    └── agent_transactions_clean.csv
```
---

## How to Regenerate Data & Run the Notebooks

1. **Clone the repository and install dependencies:**
```bash
git clone https://github.com/oloo2/plp-da-a3-duka-sales-and-agent-cleanup.git
cd plp-da-a3-duka-sales-and-agent-cleanup
pip install -r requirements.txt

```

---

2. **Regenerate the synthetic datasets (seeds 2026 and 44):**
python generate_data.py

This generates duka_sales.csv, agents.csv, and agent_transactions.csv in the working directory.

3. **Run Engagement 1 (duka_sales_exploration.ipynb):**
Open duka_sales_exploration.ipynb in Jupyter or Google Colab and run all cells (Restart session and run all) to reproduce the exploratory analysis and export outputs/premium_online_coast_capital.csv.

4. **Run Engagement 2 (agent_cleanup.ipynb):**
Open agent_cleanup.ipynb and run all cells (Restart session and run all). The notebook imports clean_agent_data() from cleaning_pipeline.py, executes the audit and cleaning rules, and exports outputs/agent_transactions_clean.csv.

---

## Engagement 1: Duka Electronics Executive Summary (Jan–Jun 2026)
Duka Electronics generated KES 71,792,500 across 1,000 orders between January and June 2026, achieving an average order value of KES 71,792.50.

Nairobi led all five branches by generating KES 26,106,100 (36.4% of total company revenue), outperforming second-place Mombasa (KES 14,003,700) by KES 12,102,400.

Laptops drove 57.9% of total revenue (KES 41,535,000) despite ranking 2nd in unit volume (639 units behind Tablets' 691 units), demonstrating that high-ticket items power top-line performance far more than unit count.

Weekday orders accounted for 723 transactions (KES 51,856,200) compared to 277 weekend orders (KES 19,936,300), while average order values stayed virtually identical across weekdays (KES 71,723.65) and weekends (KES 71,972.20).

Monthly revenue peaked in April (KES 13,518,300) and dipped to its lowest level in June (KES 10,903,400), representing a 24.0% increase from the weakest month to the strongest month.

---

## Engagement 2: Mobile Money Agent Clean-Up Summary (Before vs. After)

| Metric | Raw Extract (`agent_transactions.csv`) | Cleaned Output (`outputs/agent_transactions_clean.csv`) |
| :--- | :---: | :---: |
| **Total Transaction Rows** | 612 | **600** |
| **Unique Transaction IDs (`txn_id`)** | 600 (12 exact duplicates removed) | **600** |
| **Missing / Non-Numeric Amounts** | 20 (`15 NaN` + `5 "N/A"`) | **0** (imputed by `txn_type` median; flagged in `amount_imputed`) |
| **Distinct `txn_type` Categories** | 5 (`Deposit`, `deposit`, `DEPOSIT `, `Withdrawal`, `withdrawal`) | **2** (`Deposit`, `Withdrawal`) |
| **Date Formats (`txn_date`)** | Mixed (`YYYY-MM-DD` and `5` slash-delimited `YYYY/MM/DD`) | **100% ISO-8601 (`YYYY-MM-DD`)** |
| **High-Value Outliers ($Q_3 + 3 \times \text{IQR}$)** | 18 unflagged spikes (including 5 at KES 250,000) | **18 flagged** (`is_outlier = True`, preserved for audit) |
| **Unregistered Agent Records (`AG099`)** | 7 unlinked transactions | **7 preserved** via left join (`county = "Unknown"`) |
