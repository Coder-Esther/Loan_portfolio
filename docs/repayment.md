# Repayment (Stage 6)

From `sql/08_loan_snapshots.sql` and `sql/09_repayment.sql`. Amounts in UGX.
As-of date: **15 July 2019**, the last day with a recorded repayment. Every loan was due before
then, so every loan had its chance to be paid on time.

## On-time rate

| | Loans | Closed on time | Closed late | Still open | On-time rate | On-time rate by value |
|---|---|---|---|---|---|---|
| **All loans** | 1,159 | 809 | 275 | 75 | **69.8%** | **17.2%** |
| Not retail | 1,093 | 806 | 261 | 26 | 73.7% | 65.5% |
| Retail | 66 | 3 | 14 | 49 | 4.5% | 1.4% |

| Product | Loans | On-time rate | Still open |
|---|---|---|---|
| Airtime | 804 | 74.6% | 22 |
| Data bundles | 171 | 75.4% | 2 |
| Utility bill | 75 | 69.3% | 2 |
| Retail | 66 | 4.5% | 49 |
| TV | 35 | 60.0% | 0 |
| Movies | 5 | 20.0% | 0 |
| Financial services | 3 | 100.0% | 0 |

Movies and financial services are too small to judge. Stage 9 adds confidence intervals.

## Days late, for the 275 loans that closed late

- Half closed within 20 days of the due date, and 90% within about 81 days. The latest took 208 days.
- 66 (24.0%) closed within 7 days and 168 (61.1%) within 30 days.
- Median: 20 days for non-retail (261 loans), 53.5 days for retail (14 loans).

## How late did each loan get?

| DPD group | Not retail | Share | Retail | Share | Still open (both) |
|---|---|---|---|---|---|
| Current: never late | 806 | 73.7% | 3 | 4.5% | 0 |
| 1-7 | 64 | 5.9% | 2 | 3.0% | 0 |
| 8-30 | 100 | 9.1% | 2 | 3.0% | 0 |
| 31-60 | 55 | 5.0% | 5 | 7.6% | 0 |
| 61-90 | 25 | 2.3% | 5 | 7.6% | 0 |
| Over 90 | 43 | 3.9% | 49 | 74.2% | 75 |

Closed loans are grouped by how late they closed. Open loans are grouped by their DPD on 15 July 2019.

## Loans still open

All 75 open loans were at least 98 days past due, so all are in **default** by our definition.

| | Loans | Loan value | Outstanding, low | Outstanding, high |
|---|---|---|---|---|
| Not retail | 26 | 160,789 | 104,929 | 160,789 |
| Retail | 49 | 11,716,000 | 8,497,500 | 11,716,000 |
| **Total** | **75** | **11,876,789** | **8,602,429** | **11,876,789** |

They are 6.5% of all loans but 48.2% of all value issued.

## What stands out

1. **Counting loans hides the problem.** 69.8% of loans were paid on time, but only 17.2% of the value was.
2. **The overdue money is nearly all retail:** 98.6% of the high balance and 98.8% of the low balance.
3. **Most late loans outside retail were still repaid.** Of 287 that were late or still open, 261 closed.

## Read with care

- **Retail due dates may not match the real agreement.** Many customers paid roughly weekly, but the
  data records one due date after 30 days, so "on time" may be too strict. Even so, the
  retail loans still open were 100 days or more past that date.
- **11 open loans have repaid at least their value** and may only lack a final marker. If all 11 had been
  on time, the on-time rate would be 70.8% instead of 69.8%.
- **Every loan here has at least one repayment.** If borrowers who paid nothing were left out of the
  data, the true on-time rate is lower.
- Retail and non-retail loans differ in many ways, including size and investor. This shows where late
  payment sits, not what causes it.
