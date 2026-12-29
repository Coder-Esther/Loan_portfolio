# Data model (Stage 3)

```mermaid
erDiagram
    customers ||--|{ applications : "makes"
    customers ||--o{ loans : "receives"
    applications ||--o| loans : "becomes, if accepted"
    loans ||--|{ repayments : "is repaid by"
```

| Table | One row is | Rows | Key |
|---|---|---|---|
| `customers` | One customer | 421 | `customer_id` |
| `applications` | One application, accepted or rejected | 1,771 | `application_id` (created by us) |
| `loans` | One loan | 1,159 | `loan_id` |
| `repayments` | One repayment | 1,485 | `repayment_id` |

Built in `sql/04_model.sql`. Of the 1,771 applications, 612 were rejected and 1,159 became loans.

## The join rule

A loan can have many repayments. Joining `loans` straight to `repayments`
repeats the loan value once per repayment. **Add up repayments to one row per
loan first, then join.** The results of `sql/05_join_checks.sql`:

| Join | Rows | Total loan value (UGX) | Times correct |
|---|---|---|---|
| `loans` on its own | 1,159 | 24,648,197 | 1.00 |
| + `customers` | 1,159 | 24,648,197 | 1.00 |
| + `applications` | 1,159 | 24,648,197 | 1.00 |
| + `repayments` added up per loan | 1,159 | 24,648,197 | 1.00 |
| + raw `repayments` (wrong on purpose) | 1,485 | 77,641,131 | 3.15 |

## Good to know

- `customer_loan_number` = 1 means the first loan **in this data**. The customer may have borrowed before it starts.
- `source_default_flag` is the original `IsDefaulted`, kept for comparison only.
- Every loan has at least one repayment, which is a limit of the source data.
