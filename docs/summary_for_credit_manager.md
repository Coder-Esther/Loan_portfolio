# Loan book health: summary for the credit manager

*Xente loans issued October 2018 to March 2019, with repayments recorded to 15 July 2019. Amounts in UGX.
Where two figures are given, they are a low and a high estimate of the balance.*

## The answer

**The loan book is not healthy, and the problem is retail lending.** Everyday loans such as airtime and data were mostly
repaid. Retail loans, which began in February 2019, mostly were not, and they hold most of the money.

| | All loans | Without retail | Retail |
|---|---|---|---|
| Loans issued | 1,159 | 1,093 | 66 |
| Value issued | 24.6M | 6.1M | 18.6M |
| Paid on time, by number of loans | 69.8% | 73.7% | 4.5% |
| Still open on 15 July, all over 90 days late | 75 | 26 | 49 |
| Still owed on 15 July | 8.6M to 11.9M | 0.1M to 0.2M | 8.5M to 11.7M |

## Is it getting better or worse?

**Worse, from February.** At the end of March, 54.5% of the outstanding value was past due. PAR30, the usual warning
measure, still showed under 2%, because the new retail loans had not had time to be 30 days late. For loans issued in February
and March, 56% to 83% of the value was still unpaid 60 days after issue, against 9% to 17% for November to January.

## What should we do?

1. **Confirm one payment first.** A payment of 2.76M on the largest loan (`LoanId_294`) is marked "not confirmed".
2. **Put experienced collectors on 44 retail loans.** They hold 8.0M to 10.4M, most of what is owed.
3. **Check 11 loans before contacting anyone.** They have repaid at least their value but were never closed.
4. **Consider pausing new retail loans** until the terms, approval process and real repayment plan are reviewed.
5. **Report PAR1 and PAR by product every month,** and compare loans at the same age. PAR30 alone hid this problem.

## How far to trust this

- **Repaid amounts are inferred.** The column we used is described as the loan amount, but it behaves like repayments.
- **Risk may be understated.** Every loan in the data has at least one repayment, so customers who paid nothing may be missing.
- **Retail due dates may be wrong.** Many customers paid roughly weekly, but the data shows a single due date after 30 days.
- **The value of 18 retail loans may be overstated.** Valued at 192,000 instead of 342,000, about 45% to 47% of the March book
  was past due instead of 54.5%. The conclusion is the same.
- **We can show where late payment sits, not why.** Retail loans are also the largest and all belong to one investor.
- **This is a small, old dataset** from one company in Uganda. It does not describe other lenders or countries.
