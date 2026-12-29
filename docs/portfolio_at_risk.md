# Portfolio at risk (Stage 7)

From `sql/07_snapshot_dates.sql`, `sql/08_loan_snapshots.sql` and `sql/10_par.sql`. Amounts in UGX.
Each date uses only the loans issued and repayments made by the end of that day.

PAR30 = outstanding value of loans more than 30 days past due / outstanding value of all open loans.
Low and high are two estimates of the **balance**, explained in `definitions.md`.

## Main trend: while loans were being issued

| Month end | Open loans | Outstanding low | Outstanding high | PAR1 low / high | PAR30 low / high | PAR90 low / high |
|---|---|---|---|---|---|---|
| Oct 2018 | 2 | 41,766 | 41,766 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% |
| Nov 2018 | 73 | 491,837 | 499,201 | 8.5% / 8.4% | 0.0% / 0.0% | 0.0% / 0.0% |
| Dec 2018 | 148 | 595,839 | 629,264 | 26.9% / 28.3% | 7.0% / 6.6% | 0.0% / 0.0% |
| Jan 2019 | 195 | 1,232,515 | 1,286,205 | 21.1% / 22.9% | 10.0% / 11.4% | 0.0% / 0.0% |
| Feb 2019 | 249 | 11,138,499 | 11,483,618 | 3.6% / 3.7% | 1.5% / 1.5% | 0.4% / 0.4% |
| Mar 2019 | 250 | 16,259,987 | 19,527,498 | 54.5% / 54.5% | 1.8% / 1.7% | 0.4% / 0.4% |

## The same months, split by segment

| Month end | Not retail: PAR1 | Not retail: PAR30 | Not retail: PAR90 | Retail: PAR1 | Retail: PAR30 |
|---|---|---|---|---|---|
| Dec 2018 | 26.9% / 28.3% | 7.0% / 6.6% | 0.0% / 0.0% | no loans | no loans |
| Jan 2019 | 21.1% / 22.9% | 10.0% / 11.4% | 0.0% / 0.0% | no loans | no loans |
| Feb 2019 | 28.1% / 28.5% | 11.3% / 11.7% | 2.9% / 2.8% | 0.0% / 0.0% | 0.0% / 0.0% |
| Mar 2019 | 51.4% / 53.1% | 25.9% / 26.8% | 5.8% / 5.9% | 54.7% / 54.6% | 0.0% / 0.0% |

## Run-off: after loans stop entering the data

| Date | Open loans | Outstanding low | Outstanding high | PAR30 low / high | PAR90 low / high |
|---|---|---|---|---|---|
| 30 Apr 2019 | 156 | 12,977,305 | 17,575,369 | 56.3% / 53.1% | 0.7% / 0.5% |
| 31 May 2019 | 104 | 11,241,294 | 16,158,699 | 100.0% / 100.0% | 1.7% / 1.3% |
| 30 Jun 2019 | 78 | 8,706,729 | 12,084,789 | 100.0% / 100.0% | 71.0% / 66.5% |
| 15 Jul 2019 | 75 | 8,602,429 | 11,876,789 | 100.0% / 100.0% | 100.0% / 100.0% |

**Do not read this as the lender's real PAR.** The lender kept lending after March, but those loans are not
in `Train.csv`. With no new loans, good loans close and leave, so only late ones remain and PAR must
rise to 100%. The useful column here is the outstanding amount, which shows how slowly the old
loans were being repaid.

## Is it getting better or worse?

**Worse.**

1. **February's improvement was not real.** PAR30 fell from about 10-11% to 1.5% because 10.0 million of new
   retail loans, none yet due, made the total much bigger. Outside retail, PAR30 did not improve
   (10.0% / 11.4% to 11.3% / 11.7%).
2. **PAR1 gave the early warning in March.** It jumped to 54.5% as the first retail loans passed their due
   dates. PAR30 still showed under 2%, because no retail loan was yet more than 14 days late.
3. **Outside retail, PAR30 more than doubled in March,** to about 26%. This was not only a shrinking book: the
   value more than 30 days late also rose, from 162,215 / 173,765 to 290,880 / 323,095.
   **Added in Stage 8:** most of the new late value came from loans issued in January, a month with about twice
   December's lending. Compared at the same age, January's loans were not repaid worse than December's
   (see `cohorts.md`). There was more late money, but not a weaker group of loans.

## Low against high balance

The two balances give almost the same PAR while lending continued: PAR30 differs by 1.4 percentage points at most.
The *amount* outstanding is much less certain: 16.3 to 19.5 million at the end of March.
The low balance gives the higher PAR on some dates, for example June's PAR90.

## What if the 342,000 loans were really worth 192,000?

| Date | Outstanding high: recorded | Outstanding high: what if | PAR1 low / high: recorded | PAR1 low / high: what if |
|---|---|---|---|---|
| Feb 2019 | 11,483,618 | 8,783,618 | 3.6% / 3.7% | 4.8% / 4.8% |
| Mar 2019 | 19,527,498 | 16,827,498 | 54.5% / 54.5% | 45.4% / 47.2% |

The conclusion stays the same: about half the book was past due by the end of March.

## Read with care

- Retail due dates may not match the real instalment agreement, so retail PAR1 may be too strict.
- Every loan here has at least one repayment, so PAR may be too low.
- On 31 October 2018 only 2 loans were open, so early percentages mean little.
