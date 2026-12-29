# Building the Power BI dashboard (Stage 11)

`run.py` saves ten CSV files in `powerbi/data/`. They hold loan-level rows from the Zindi data, so they are not in
Git. A `.pbix` file contains the same rows, so it is excluded too. **Share screenshots, not the `.pbix` file.**

The DAX in `measures.dax` has not been run in Power BI yet. The check figures below were calculated in SQL
from the same CSV files, so use them to confirm each measure.

## 1. Load the data

1. **File > Options and settings > Options > Current file > Data load:** turn off **Auto date/time** and
   **Autodetect new relationships after data is loaded**.
2. **Get data > Text/CSV**, and load all ten files.
3. In **Transform data**, check the column types:
   - Every `dpd_group` column must be **Text**. Power BI could read "1-7" as a date.
   - `date`, `month_start`, `as_of_date`, `applied_date`, `cohort_month` and `last_paid_date` must be **Date**.
   - Amounts and `loss_rate` must be **Decimal number**.
4. In the `dim_dpd_group` table, select `dpd_group` and set **Sort by column** to `dpd_sort`.

## 2. Create the relationships

Dimensions filter facts. Create each one in **Model view** as **Many to one**, **Single** direction.

| From (many) | To (one) |
|---|---|
| `fact_applications[applied_date]` | `dim_date[date]` |
| `fact_applications[customer_id]` | `dim_customer[customer_id]` |
| `fact_applications[product_category]` | `dim_product[product_category]` |
| `fact_applications[loan_id]` | `dim_loan[loan_id]` |
| `fact_loan_snapshots[as_of_date]` | `dim_snapshot_date[as_of_date]` |
| `fact_loan_snapshots[customer_id]` | `dim_customer[customer_id]` |
| `fact_loan_snapshots[product_category]` | `dim_product[product_category]` |
| `fact_loan_snapshots[loan_id]` | `dim_loan[loan_id]` |
| `fact_loan_snapshots[dpd_group]` | `dim_dpd_group[dpd_group]` |
| `fact_loan_ages[cohort_month]` | `dim_date[date]` |
| `fact_loan_ages[product_category]` | `dim_product[product_category]` |
| `fact_loan_ages[loan_id]` | `dim_loan[loan_id]` |

`provision_rates` has no relationship on purpose. The provision measures look up the rate themselves.

| Table | One row is |
|---|---|
| `fact_applications` | One application, with its loan and outcome if accepted |
| `fact_loan_snapshots` | One open loan on one snapshot date |
| `fact_loan_ages` | One loan at one age (30, 60, 90, 120 or 150 days) |

## 3. Add the measures and check them

Paste each measure from `measures.dax`. Put them on a blank page as cards and compare. If one is wrong, check
the relationships first.

**No filters**

| Measure | Expected |
|---|---|
| Applications / Loans | 1,771 / 1,159 |
| Approval Rate | 65.4% |
| Value Issued | 24,648,197 |
| Average Loan / Median Loan | 21,267 / 2,000 |
| Borrowers / Repeat Borrowers | 239 / 129 |
| On-Time Rate / by Value | 69.8% / 17.2% |

**With one snapshot date selected**

| Measure | 31 March 2019 | 15 July 2019 |
|---|---|---|
| Open Loans | 250 | 75 |
| Outstanding Low | 16,259,987 | 8,602,429 |
| Outstanding High | 19,527,498 | 11,876,789 |
| PAR1 High | 54.5% | 100.0% |
| PAR30 Low / High | 1.8% / 1.7% | 100.0% / 100.0% |
| PAR30 High, not retail | 26.8% | 100.0% |
| Overdue Loans | 143 | 75 |
| Overdue Low | 8,857,904 | 8,602,429 |
| Provision Low / High, middle | 977,132 / 1,148,444 | 6,451,822 / 8,907,592 |

**February 2019 cohort**

| Age | Cohort Open Share | Cohort Unpaid Value Low / High |
|---|---|---|
| 60 | 25.0% | 64.6% / 82.5% |
| 120 | 13.6% | 53.6% / 68.8% |
| 150 | empty (too recent) | empty (too recent) |

## 4. Page layouts

Use the same style on every page: retail in one strong colour, everything else in grey, and one accent colour for warnings.
Give each page a title that states the finding, not just the topic.

### Page 1: Overview

Title: **Retail is 6% of loans but 75% of the money lent**

```
+--------------------------------------------------------------------------+
| Title                                       Slicers: segment, month      |
+------------+-------------+--------------+--------------+-----------------+
| Loans      | Value       | Approval     | On-time rate | On-time rate    |
|            | issued      | rate         | by count     | by value        |
+------------+-------------+--------------+--------------+-----------------+
| Stacked columns:                       | Bar: Value Issued by product    |
| Value Issued by month, by segment      |                                 |
+----------------------------------------+---------------------------------+
| Line: Approval Rate by month,          | Table: product, Loans,          |
| by segment                             | Median Loan, On-Time Rate       |
+----------------------------------------+---------------------------------+
```

- Month axis: `dim_date[month_start]`, set to **Categorical** and formatted `mmm yyyy`.
- Put the two on-time cards side by side. The gap between them is the message.

### Page 2: Portfolio at risk

Title: **PAR30 looked safe in March, but half the book was already past due**

```
+--------------------------------------------------------------------------+
| Title                                       Slicer: segment              |
+----------------+----------------+----------------+-----------------------+
| Outstanding    | PAR1           | PAR30          | PAR90                 |
| low and high   | low and high   | low and high   | low and high          |
+----------------+----------------+----------------+-----------------------+
| Line: PAR1 High and PAR30 High         | Line: PAR30 High by segment     |
| by snapshot date                       | by snapshot date                |
+----------------------------------------+---------------------------------+
| Stacked columns: Outstanding High by snapshot date, by dpd_group         |
+--------------------------------------------------------------------------+
| Note: low and high are two estimates of the balance. See definitions.    |
+--------------------------------------------------------------------------+
```

- Add `dim_snapshot_date[period]` as a **page filter set to lending**. The later months only run off and would mislead.
- With that filter, the cards show the last lending date, 31 March 2019.
- Do not add a `dpd_group` slicer here. It would remove current loans from the bottom of the fraction and break PAR.

### Page 3: Cohorts

Title: **Loans issued from February were repaid far more slowly**

```
+--------------------------------------------------------------------------+
| Title                                       Slicer: segment              |
+--------------------------------------------------------------------------+
| Matrix: rows = cohort month, columns = age_days,                         |
| values = Cohort Unpaid Value High, with background colour                |
+----------------------------------------+---------------------------------+
| Line: Cohort Open Share by age_days,   | Table: cohort month,            |
| one line per cohort month              | Cohort Loans                    |
+----------------------------------------+---------------------------------+
| Note: empty = too recent to judge. October 2018 has only 15 loans.       |
+--------------------------------------------------------------------------+
```

- Use `fact_loan_ages[cohort_month]` for the rows. Turn off row and column totals, because mixing ages means nothing.
- Set `age_days` to **Don't summarize**, so Power BI does not add the ages up.

### Page 4: Collections

Title: **44 retail loans hold most of the overdue money**

```
+--------------------------------------------------------------------------+
| Title                       Slicers: snapshot date (single), scenario    |
+----------------+----------------+----------------+-----------------------+
| Overdue Loans  | Overdue        | Overdue        | Provision             |
|                | Customers      | low and high   | low and high          |
+----------------+----------------+----------------+-----------------------+
| Bar: Overdue Low by suggested_action   | Columns: Overdue High           |
|                                        | by dpd_group                    |
+----------------------------------------+---------------------------------+
| Table: priority, loan_id, product, days_past_due, outstanding_low,       |
| outstanding_high, last_paid_date, suggested_action (sorted by priority)  |
+--------------------------------------------------------------------------+
| Note: provision rates are assumptions, not forecasts.                    |
+--------------------------------------------------------------------------+
```

- Set the snapshot date slicer to **Single select**, starting at 15 July 2019. The title is true for that date only.
- In the bar chart and the table, filter `days_past_due` to 1 or more. In the table, set numbers to **Don't summarize**.
- Slicer for scenario: `provision_rates[scenario]`.
