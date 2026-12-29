# Collections and provision scenario (Stage 10)

From `sql/13_collections.sql` and `sql/14_provision.sql`. Amounts in UGX.

## Who to contact first (15 July 2019)

75 overdue loans, 71 customers. Ranked by low outstanding balance, then by days late.

| Suggested action | When it applies | Loans | Outstanding low | Outstanding high |
|---|---|---|---|---|
| 1. Check records before contact | Has repaid at least the loan value, but no final payment recorded | 11 | 0 | 429,000 |
| 4. Still paying: agree a plan | Over 30 days late, paid within the last 30 days | 7 | 504,545 | 940,000 |
| **5. Assign to a senior collector** | Over 30 days late, owes 50,000 or more, no recent payment | **44** | **8,012,500** | **10,398,000** |
| 7. Final low-cost contact, then review for write-off | Over 90 days late, owes less than 50,000, no recent payment | 13 | 85,384 | 109,789 |

Actions 2, 3 and 6 are for loans up to 90 days late. None were left by 15 July.

- The first 16 loans on the list cover 50.1% of the outstanding low balance, and the first 40 cover 91.8%.
- The first 48 are all retail and cover 98.8%.

Rows are numbered by action, not by urgency. Within an action, work in `priority` order.

## Before calling anyone

1. **Confirm one very large payment.** `LoanId_294` (value 2,500,000) closed with a single payment of 2,760,000 on
   26 June 2019 that is marked as **not confirmed**. If it never arrived, this would be the largest debt on the
   list: 2,091,000 (low) to 2,500,000 (high).
2. **Check the 11 loans that look repaid.** Chasing someone who has already paid harms the customer and the lender.
3. **Check what retail customers actually agreed to.** Many paid roughly weekly, so an instalment plan may exist that
   the data does not show.
4. **Contact each customer once,** not once per loan. `customer_overdue_loans` shows who has several.

## Acting earlier: 31 March 2019

| Suggested action | Loans | Outstanding low | Outstanding high |
|---|---|---|---|
| 1. Check records before contact | 9 | 0 | 29,000 |
| 2. Send a reminder (1-7 days late) | 32 | 2,976,540 | 3,882,830 |
| 3. Call the customer (8-30 days late) | 63 | 5,590,484 | 6,410,243 |
| 4. Still paying: agree a plan | 2 | 32,765 | 43,430 |
| 6. Call and offer a plan (31-90 days late) | 29 | 193,349 | 205,399 |
| 7. Final low-cost contact, then review | 8 | 64,766 | 66,766 |

Nearly all of the overdue money was at most 30 days late at that point. That was the time for quick
reminders and calls. We cannot show from this data that earlier contact would have changed the outcome.

## Loss provision scenario

A provision is money set aside for loans that may not be repaid.
**The rates are our own assumptions, made up for illustration.** They do not come from the data, the lender or any
regulator. Edit `assumptions/provision_rates.csv` and run `run.py` to change them.

| DPD group | Mild | Middle | Severe |
|---|---|---|---|
| Current | 1% | 2% | 5% |
| 1-7 | 3% | 5% | 10% |
| 8-30 | 5% | 10% | 20% |
| 31-60 | 15% | 25% | 40% |
| 61-90 | 30% | 50% | 70% |
| Over 90 | 50% | 75% | 100% |

| Date | Outstanding (low / high) | Mild | Middle | Severe |
|---|---|---|---|---|
| 31 March 2019 | 16,259,987 / 19,527,498 | 518,809 / 610,623 | 977,132 / 1,148,444 | 1,960,401 / 2,311,070 |
| 15 July 2019 | 8,602,429 / 11,876,789 | 4,301,215 / 5,938,395 | 6,451,822 / 8,907,592 | 8,602,429 / 11,876,789 |

**The March scenario looks far too small in hindsight.** The middle case set aside about 1.0 to 1.1 million. By 15 July,
8.6 to 11.9 million of that same March book was still unpaid. Unpaid is not the same as lost, but it shows the weakness
of rates based only on days late: a new product that has not had time to be late looks safe.

## Read with care

- The actions and the limits (50,000 and 30 days) are suggestions, not the lender's policy.
- The low balance leaves out fees, so the lender's own records may show more owed.
- The list only includes loans issued by 31 March 2019, and it is historical. It must not be used to contact anyone.
- No regulator's provisioning rules are applied here.
