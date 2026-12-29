# Portfolio overview (Stage 5)

From `sql/06_overview.sql`. Amounts in UGX. Period: 21 September 2018 to 31 March 2019.

## Headline

| Measure | Result |
|---|---|
| Applications | 1,771 |
| Loans issued | 1,159 |
| Approval rate, by application | 65.4% |
| Applicants who received at least one loan | 56.8% (239 of 421) |
| Value issued | 24,648,197 |
| Average loan | 21,267 |
| Median loan | 2,000 |
| Borrowers with more than one loan | 54.0% (129 of 239) |

The average is about ten times the median because a few large loans pull it up.
**The median describes a typical loan better.**

## By month

| Month | Applications | Loans | Approval rate | Value issued | Median loan | Repeat share of loans |
|---|---|---|---|---|---|---|
| Sep 2018 (from the 21st) | 6 | 0 | 0.0% | 0 | none | none |
| Oct 2018 | 23 | 15 | 65.2% | 72,431 | 1,000 | 60.0% |
| Nov 2018 | 169 | 110 | 65.1% | 606,835 | 2,000 | 64.5% |
| Dec 2018 | 340 | 242 | 71.2% | 862,858 | 2,000 | 81.0% |
| Jan 2019 | 330 | 248 | 75.2% | 1,677,520 | 2,000 | 86.3% |
| Feb 2019 | 572 | 316 | 55.2% | 11,504,998 | 3,000 | 77.2% |
| Mar 2019 | 331 | 228 | 68.9% | 9,923,555 | 3,500 | 81.6% |

## By product

| Product | Applications | Loans | Approval rate | Value issued | Share of value | Median loan |
|---|---|---|---|---|---|---|
| Retail | 187 | 66 | 35.3% | 18,582,100 | 75.4% | 192,000 |
| Airtime | 1,158 | 804 | 69.4% | 3,201,638 | 13.0% | 2,000 |
| Utility bill | 125 | 75 | 60.0% | 1,477,973 | 6.0% | 11,200 |
| Data bundles | 238 | 171 | 71.8% | 683,750 | 2.8% | 2,000 |
| TV | 54 | 35 | 64.8% | 658,836 | 2.7% | 11,330 |
| Movies | 5 | 5 | 100.0% | 41,500 | 0.2% | 10,000 |
| Financial services | 4 | 3 | 75.0% | 2,400 | 0.0% | 750 |

Movies and financial services are too small to judge.

## What stands out

1. **Retail changed the book in February 2019.** There are no retail applications before then.
   Retail is 5.7% of loans (66 of 1,159) but 75.4% of value.
2. **Without retail, value issued fell after January:** 1,677,520, then 1,508,898, then 1,337,555.
   The growth in total value comes from retail.
3. **February's lower approval rate has two parts.** Retail approved only 29.1% that month, and
   approval on everything else also fell, from 75.2% to 63.2%.
4. **Three loans issued on 5 March 2019 total 4,100,000,** which is 41.3% of March's value.
5. **A few customers borrow very often.** The ten most frequent borrowers took 347 loans (29.9%)
   but only 4.9% of value. One customer took 97.

## Read with care

- "Repeat" means the customer has an earlier loan **in this data**. Early months look less
  repeat-heavy partly because the data had only just begun.
- `requested_value` on rejected rows is not money lent and is left out of value issued.
- 18 retail loans of 342,000 may be overstated (decision 4 in `decisions.md`).
- This stage says nothing about repayment. Growth is not the same as health.
