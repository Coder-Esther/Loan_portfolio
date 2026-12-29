# Definitions (Stage 4)

**Status: agreed on 29 December 2026, before any results were calculated.**

All amounts are in UGX. Days are counted by calendar date, ignoring the time of day.

## 1. As-of date

The date we are looking at the loan book from. We use only what was known by the
end of that day: loans issued and repayments made on or before it.

## 2. Terms

| Term | Definition |
|---|---|
| **Disbursed** | `loan_value` on the day the loan was issued. Fees are not included. |
| **Closed** | A final payment is recorded on or before the as-of date. If there are several, the first one counts. |
| **Open** | Issued on or before the as-of date and not closed. |
| **Outstanding, high** | The full `loan_value` of an open loan. Ignores part-payments. |
| **Outstanding, low** | `loan_value` minus repayments so far, never below zero. Treats every repayment as reducing the loan first, before any fee. |
| **Days past due (DPD)** | For an open loan: as-of date minus due date. Zero if not yet due. |
| **Days late** | For a closed loan: first final payment date minus due date. Zero if paid by the due date. |
| **Late** | At least 1 day past the due date. Paying on the due date is on time. |
| **Default** | Open and more than 90 days past due. |
| **PAR1** | Outstanding value of open loans with DPD of 1 or more / total outstanding value of all open loans |
| **PAR30** | The same, with DPD over 30 |
| **PAR90** | The same, with DPD over 90 |

DPD groups: current (0), 1-7, 8-30, 31-60, 61-90, over 90.
So PAR30 is exactly the last three groups, and PAR90 is the last group.

A closed loan has nothing outstanding, so it leaves both the top and the bottom of PAR.
PAR counts the **whole** outstanding value of a late loan, not only a missed instalment.

## 3. Worked example: one loan over time

Value 1,000. Issued 1 January 2019, due 31 January.
Pays 400 on 20 February, then a final 700 on 10 March.

| As-of date | Status | DPD | Outstanding low | Outstanding high | Counts in |
|---|---|---|---|---|---|
| 31 January | Open, current | 0 | 1,000 | 1,000 | No PAR |
| 28 February | Open, late | 28 | 600 | 1,000 | PAR1 only |
| 31 March | Closed | none | 0 | 0 | Left the book |

It closed 38 days late.

## 4. Worked example: PAR for a small book

| Loan | Value | Repaid so far | DPD | Outstanding low | Outstanding high |
|---|---|---|---|---|---|
| A | 1,000 | 0 | 0 | 1,000 | 1,000 |
| B | 1,000 | 500 | 10 | 500 | 1,000 |
| C | 2,000 | 1,500 | 45 | 500 | 2,000 |
| **Total** | | | | **2,000** | **4,000** |

| Measure | Low balance | High balance |
|---|---|---|
| PAR1 (B + C) | 1,000 / 2,000 = 50% | 3,000 / 4,000 = 75% |
| PAR30 (C) | 500 / 2,000 = 25% | 2,000 / 4,000 = 50% |

**"Low" and "high" describe the balance, not the PAR percentage.** If the borrowers
who are up to date have repaid the most, the low balance gives the *higher* PAR:

| Loan | Value | Repaid so far | DPD | Outstanding low | Outstanding high |
|---|---|---|---|---|---|
| D | 1,000 | 500 | 0 | 500 | 1,000 |
| E | 1,000 | 0 | 45 | 1,000 | 1,000 |

PAR30 is 1,000 / 1,500 = 67% on the low balance and 1,000 / 2,000 = 50% on the high balance.
We therefore always show both and label them by balance.

## 5. Choices that need care

- **`IsDefaulted` is not used.** It is documented as "exceeded agreed payback time", but
  272 of the 275 loans that finished late are marked as not defaulted. We compare against it only.
- **One due date per loan.** The data has no instalment schedule. Many retail customers paid
  roughly weekly, so their real agreement may differ from the recorded 30 days. Results are
  shown with and without retail.
- **Missing final markers.** 11 loans have no final payment but have repaid at least their
  value. They stay open. Their low balance is zero and their high balance is the full value,
  so the range shows the doubt.
- **Default needs time to observe.** Repayments are recorded until 15 July 2019, so a loan can
  only be seen as over 90 days past due if it was due before 16 April 2019.
- **Never-paid loans are absent.** Every loan has at least one repayment, so late and default
  figures may be too low.
