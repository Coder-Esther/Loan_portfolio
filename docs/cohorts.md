# Cohorts (Stage 8)

From `sql/11_cohorts.sql`. A cohort is all loans issued in the same month. We compare cohorts at the same **age**
(days since issue), so a young loan is never compared with an old one.

Loans are due at age 30. So "open at age 60" means not closed 30 days after the due date.

**"Too recent"** means at least one loan in the cohort had not reached that age by 15 July 2019, the last
day with a repayment. The figure is left out, because it could still change.

## Loans outside retail: share still open, by number of loans

| Issued | Loans | Age 30 (due) | Age 60 | Age 90 | Age 120 | Age 150 |
|---|---|---|---|---|---|---|
| Oct 2018 (small group) | 15 | 13.3% | 13.3% | 13.3% | 13.3% | 13.3% |
| Nov 2018 | 110 | 30.0% | 14.5% | 10.9% | 8.2% | 7.3% |
| Dec 2018 | 242 | 23.6% | 8.7% | 5.8% | 3.7% | 3.7% |
| Jan 2019 | 248 | 19.8% | 7.7% | 5.2% | 3.2% | 2.4% |
| **Feb 2019** | 277 | **32.9%** | **15.9%** | 7.6% | 4.7% | too recent |
| Mar 2019 | 201 | 27.4% | 10.4% | 3.0% | too recent | too recent |

## Retail loans: share still open, by number of loans

| Issued | Loans | Age 30 (due) | Age 60 | Age 90 | Age 120 | Age 150 |
|---|---|---|---|---|---|---|
| Feb 2019 | 39 | 97.4% | 89.7% | 82.1% | 76.9% | too recent |
| Mar 2019 (small group) | 27 | 92.6% | 88.9% | 81.5% | too recent | too recent |

## All loans: share of value still unpaid (low / high balance)

| Issued | Value issued (UGX) | Age 30 (due) | Age 60 | Age 90 | Age 120 | Age 150 |
|---|---|---|---|---|---|---|
| Oct 2018 (small group) | 72,431 | 57.7% / 57.7% | 57.7% / 57.7% | 57.7% / 57.7% | 57.7% / 57.7% | 57.7% / 57.7% |
| Nov 2018 | 606,835 | 35.3% / 42.9% | 13.3% / 17.4% | 10.3% / 11.5% | 6.1% / 7.2% | 3.8% / 4.9% |
| Dec 2018 | 862,858 | 25.4% / 26.3% | 9.3% / 10.3% | 7.5% / 8.1% | 6.3% / 6.5% | 6.3% / 6.5% |
| Jan 2019 | 1,677,520 | 40.8% / 41.7% | 10.0% / 10.9% | 8.0% / 8.8% | 6.7% / 7.5% | 2.9% / 3.7% |
| **Feb 2019** | 11,504,998 | 79.4% / 92.5% | **64.6% / 82.5%** | 56.9% / 72.9% | 53.6% / 68.8% | too recent |
| **Mar 2019** | 9,923,555 | 68.9% / 86.1% | **56.0% / 82.5%** | 47.0% / 78.2% | too recent | too recent |

A small group has fewer than 30 loans, so one or two loans move its percentage a lot.

## What stands out

1. **By value, repayment collapsed for loans issued from February,** when retail lending began. At age 60, 56-83% of
   the value was unpaid, against 9-17% for November to January.
2. **Outside retail there was no steady decline.** Loans improved from November to January, slipped in
   February, and partly recovered in March.
3. **February's non-retail loans were slower, but most still closed.** 15.9% were open at age 60, about twice
   January's 7.7%. By age 120 the gap was small: 4.7% against 3.2%.
4. **Retail did not improve in its second month.** About 82% of loans were still open at age 90 in both cohorts.

## Read with care

- Retail may have followed a longer instalment plan than the recorded 30 days. Ages 90 and 120 are a fairer
  test than age 30, and most retail loans were still open then.
- There are only six cohorts, and October has 15 loans. This is too few to call a trend.
- February differs from other months in several ways. This shows when repayment changed, not why.
