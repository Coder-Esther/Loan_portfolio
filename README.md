# How healthy is this loan book?

A credit portfolio analysis in SQL. It answers a credit manager's question: **how much is overdue, is it getting better
or worse, which loans are behind it, and what should we do?**

The data covers 1,159 loans issued by Xente, a digital lender in Uganda, between October 2018 and March 2019 (amounts in UGX).

**Short on time?** Read the [one-page summary](docs/summary_for_credit_manager.md).

## Key findings

1. **Most loans were repaid, but most of the money was not.** 69.8% of loans were paid on time, but only 17.2% of the value.
2. **The problem is concentrated in retail loans.** They are 6% of loans but 75% of the value, and only 3 of 66 were paid on time.
3. **The usual risk measure missed it.** At the end of March 2019, 54.5% of the outstanding value was past due, while PAR30 showed
   under 2%. New retail loans had made the total bigger before they were old enough to be 30 days late.
4. **New borrowers are not the problem.** They look riskier overall (45% late against 26%), but outside retail both groups are at 26%.
5. **44 retail loans hold most of the overdue money,** so collections can be focused.

| Month end | Outstanding, low to high | PAR1 | PAR30 | PAR30 without retail |
|---|---|---|---|---|
| Dec 2018 | 0.6M to 0.6M | 26.9% / 28.3% | 7.0% / 6.6% | 7.0% / 6.6% |
| Jan 2019 | 1.2M to 1.3M | 21.1% / 22.9% | 10.0% / 11.4% | 10.0% / 11.4% |
| Feb 2019 | 11.1M to 11.5M | 3.6% / 3.7% | 1.5% / 1.5% | 11.3% / 11.7% |
| Mar 2019 | 16.3M to 19.5M | 54.5% / 54.5% | 1.8% / 1.7% | 25.9% / 26.8% |

PAR (portfolio at risk) is the share of outstanding value on loans past a number of days late. Each cell shows PAR on
the low / high estimate of the balance.

## Problems in the data, and how they were handled

| Problem | What was done |
|---|---|
| One loan can appear on many rows. Adding up the raw rows overstates lending 3.2 times | Built separate tables with enforced keys, and tested that joins keep the total |
| No column is documented as the amount repaid | Found that `AmountLoan` behaves like repayments, and reported a low and a high balance |
| The default flag does not match its own definition | Calculated lateness from dates instead |
| Loans stop entering the data after March 2019 | Kept later months apart, because PAR then rises to 100% automatically |
| A few customers hold many loans | Widened the confidence intervals to allow for it |

## How it works

`run.py` runs the SQL files in number order and builds a DuckDB database.

| Step | SQL | Findings |
|---|---|---|
| Load, check and clean | [01](sql/01_load.sql), [02](sql/02_checks.sql), [03](sql/03_clean.sql) | [Cleaning log](docs/cleaning_log.md) |
| Data model | [04](sql/04_model.sql), [05](sql/05_join_checks.sql) | [Data model](docs/data_model.md) |
| Portfolio overview | [06](sql/06_overview.sql) | [Overview](docs/overview.md) |
| Loan status on any date | [07](sql/07_snapshot_dates.sql), [08](sql/08_loan_snapshots.sql) | [Definitions](docs/definitions.md) |
| Repayment | [09](sql/09_repayment.sql) | [Repayment](docs/repayment.md) |
| Portfolio at risk | [10](sql/10_par.sql) | [Portfolio at risk](docs/portfolio_at_risk.md) |
| Cohorts | [11](sql/11_cohorts.sql) | [Cohorts](docs/cohorts.md) |
| Where late payment is concentrated | [12](sql/12_risk_drivers.sql) | [Risk drivers](docs/risk_drivers.md) |
| Collections and provisions | [13](sql/13_collections.sql), [14](sql/14_provision.sql) | [Collections](docs/collections.md) |
| Power BI star schema | [15](sql/15_powerbi_star.sql) | [Dashboard guide](powerbi/README.md) |

The definitions of outstanding, days past due, default and PAR were [agreed in writing](docs/definitions.md) before any were
calculated. Other choices are in the [decisions log](docs/decisions.md).

**Skills shown:** SQL (CTEs, window functions, date logic, grouping sets), dimensional modelling, credit risk measures,
confidence intervals, automated testing, DAX.

## Run it yourself

You need Python 3.14 and the data from Zindi (see [data/raw/README.md](data/raw/README.md)). In Windows PowerShell:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
.\.venv\Scripts\python.exe -m pytest
```

The tests include small loan books worked out by hand, so the days past due and PAR calculations can be checked on paper.

## Limitations

- **Repaid amounts are inferred,** so balances are a range, not exact figures.
- **Every loan has at least one repayment.** Borrowers who paid nothing may be missing, so risk may be understated.
- **Retail due dates may not match the real agreement.** Many customers paid roughly weekly, but only one due date is recorded.
- **Six months of lending** is too short to judge a long-term trend, and the newest loans cannot be judged at older ages.
- **Patterns are not causes.** Product, loan size and investor overlap in retail and cannot be separated.
- **One company, one country, 2018 to 2019.** The results should not be applied to other lenders or to Kenya.
- **Loss rates are made-up assumptions** for a what-if scenario, not estimates.

This project measures the loan book. It does not predict which customers will default.

## Data

Xente credit scoring challenge, from Zindi. The data is not included in this repository.
