# Decisions log

Choices agreed before the analysis. Row-level cleaning decisions are added in Stage 2.

| # | Decision | Why |
|---|---|---|
| 1 | Treat `AmountLoan` as the amount repaid, not the loan value | It varies between rows of the same loan, and on finished loans it nearly always adds up to at least the loan value. Strong evidence, not proof. |
| 2 | Report outstanding value as a range | Low = `Value` minus repayments so far, never below zero. High = full `Value` until the final payment. Both exclude fees. |
| 3 | Fill two missing due dates with issue date + 30 days | Every other loan has a 30-day term. |
| 4 | Keep the recorded value of loans of 342,000 | All four that finished closed after 192,000 was paid. We will show how PAR changes if the true value was 192,000. |
| 5 | Count one application per rejected row and one per loan | `TransactionId` is reused, so it is not a safe key. Approval per customer is shown too, because some customers retried. |
| 6 | Compare investors instead of channels | The data has only one channel. All retail loans belong to one investor, so investor and product cannot be fully separated. |

## Known limitation

Every loan in the data has at least one repayment. Borrowers who never paid
anything may have been left out, so risk may be understated.
