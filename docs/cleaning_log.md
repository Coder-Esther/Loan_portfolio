# Cleaning log (Stage 2)

Input: `Train.csv`, 2,100 rows. Output: `clean_rows`, 2,097 rows
(612 rejected applications and 1,485 repayments on 1,159 loans).

"Check" is the check number in `sql/02_checks.sql`. The changes are made in `sql/03_clean.sql`.

## Changed

| Check | Problem | Affected | Decision | Reason |
|---|---|---|---|---|
| 5, 6 | Three loans are linked to two transactions, so their repayment appears twice | 3 rows removed | Keep the copy whose transaction is closest to the issue time | Counting a repayment twice would understate what is owed |
| 11 | No due date | 2 loans filled | Issue date + 30 days, marked in `due_date_was_filled` | Every other loan has a 30-day term |

## Kept, with a note

| Check | What we saw | Affected | Decision | Reason |
|---|---|---|---|---|
| 1 | A loan can span several rows | 150 loans | Build one row per loan in Stage 3 | Each accepted row is a repayment, not a loan |
| 3 | `AmountLoan` changes within a loan | 137 loans | Rename to `repaid_amount` | It behaves like a repayment (decision 1 in `decisions.md`) |
| 7 | Rejected rows share a `TransactionId` | 10 rows | Keep all, and do not use it as a key | Times, and often customers, differ |
| 8 | Loan issued within 60 seconds of an identical one | 37 loans | Keep all | Each has its own `LoanId` and repayments. They could be double clicks, but the money was repaid separately |
| 12 | No `LoanApplicationId` | 5 rows, 3 loans | Keep, and do not use it as a key | Everything needed to measure the loan is present |
| 13 | No `ThirdPartyId` | 2 rows | Keep | The column is not used |
| 17 | Issued about 15 hours after the transaction | 1 loan | Keep | Slow, not impossible |
| 19 | `Amount` differs from `Value` | 105 rows, 90 loans | Use `Value` as the loan value | On utility bills repaid in one payment within a day, borrowers paid 1.04 x `Value` (4 loans), the usual ratio for airtime, data and TV too. Measured against `Amount`, it ranges from 1.11 to 1.20 |
| 20 | No final payment | 75 loans | Keep as unfinished | These are the loans the project is about |
| 21 | Three final payments on one loan (`LoanId_62`) | 1 loan | Keep all three payments | All were made before the due date, so lateness is unaffected |
| 22 | Repayment not confirmed by the third party | 26 repayments, UGX 3,222,292 | Keep | The definition says "loan order succeeded", which is unclear. One repayment of UGX 2,760,000 is most of the value |

## Passed

No fully identical rows, no loan details on rejected rows, no missing payment
dates, no repayments before issue, no due dates before issue, no zero or
negative amounts, and customer, value and issue date never change within a loan.
