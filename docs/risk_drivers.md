# Where late payment is concentrated (Stage 9)

From `sql/12_risk_drivers.sql`, seen from 15 July 2019. **These are patterns, not causes.**

- **Late rate:** share of loans not closed by the due date.
- **95% interval:** the range that plausibly holds the true rate. A wide range means we know little.
- **Effective loans:** how many independent loans the group is really worth (explained below).
- **Small group:** fewer than 30 loans or fewer than 30 borrowers. Do not draw conclusions from these.

## By product

| Product | Loans | Borrowers | Effective loans | Late rate | 95% interval | Over 30 days late | Small group |
|---|---|---|---|---|---|---|---|
| **Retail** | 66 | 66 | 66 | **95.5%** | 87.5% to 98.4% | 89.4% | |
| Airtime | 804 | 149 | 103 | 25.4% | 18.0% to 34.6% | 10.6% | |
| Data bundles | 171 | 63 | 94 | 24.6% | 17.0% to 34.2% | 12.9% | |
| Utility bill | 75 | 38 | 68 | 30.7% | 21.0% to 42.4% | 13.3% | |
| TV | 35 | 22 | 21 | 40.0% | 22.3% to 60.8% | 14.3% | yes |
| Movies | 5 | 3 | 4 | 80.0% | 33.0% to 97.0% | 20.0% | yes |
| Financial services | 3 | 1 | 3 | 0.0% | 0.0% to 56.2% | 0.0% | yes |

The other comparisons **leave out retail**. Otherwise they would mostly show who took a retail loan.

## By loan size, without retail

| Loan size (UGX) | Loans | Borrowers | Effective loans | Late rate | 95% interval | Over 30 days late | Small group |
|---|---|---|---|---|---|---|---|
| Up to 1,000 | 401 | 84 | 43 | 21.7% | 12.0% to 36.0% | 10.2% | |
| 1,001 to 5,000 | 446 | 116 | 189 | 25.8% | 20.1% to 32.5% | 10.3% | |
| 5,001 to 20,000 | 205 | 96 | 117 | 33.7% | 25.7% to 42.6% | 15.6% | |
| 20,001 to 100,000 | 39 | 11 | 16 | 38.5% | 19.0% to 62.5% | 10.3% | yes |
| Over 100,000 | 2 | 2 | 2 | 50.0% | 9.5% to 90.5% | 0.0% | yes |

## New and repeat borrowers

| | Loans | Late rate | 95% interval | Over 30 days late | 95% interval |
|---|---|---|---|---|---|
| **All loans:** new | 239 | 45.2% | 39.0% to 51.5% | 36.4% | 30.6% to 42.7% |
| **All loans:** repeat | 920 | 26.3% | 19.2% to 34.9% | 10.3% | 6.7% to 15.6% |
| **Without retail:** new | 176 | 26.1% | 20.2% to 33.1% | 16.5% | 11.7% to 22.7% |
| **Without retail:** repeat | 917 | 26.3% | 19.1% to 34.9% | 10.3% | 6.6% to 15.5% |

## By investor, without retail

| Investor | Loans | Borrowers | Effective loans | Late rate | 95% interval | Small group |
|---|---|---|---|---|---|---|
| InvestorId_1 | 933 | 157 | 121 | 25.4% | 18.5% to 33.9% | |
| InvestorId_2 | 156 | 22 | 77 | 32.1% | 22.7% to 43.1% | yes |
| InvestorId_3 | 4 | 2 | 4 | 0.0% | 0.0% to 49.0% | yes |

**Channel** cannot be compared: every row has the same channel.

## What stands out

1. **Retail is the only clear difference.** Its interval (87.5% to 98.4%) is far from those of airtime, data
   bundles and utility bills, which overlap one another.
2. **"New borrowers are riskier" disappears without retail.** Overall, new borrowers were late on 45.2% of loans and repeat
   borrowers on 26.3%. But 63 of the 66 retail loans were first loans. Without retail the rates are 26.1% and 26.3%.
3. **Larger non-retail loans were late more often, but this is not proven.** The rate rises with size, yet the
   intervals overlap.
4. **Product, size and investor cannot be separated for retail.** 64 of the 66 loans over 100,000 are retail, and every
   retail loan belongs to InvestorId_2. We cannot say which of these matters.

## Why "effective loans"?

A normal interval treats every loan as independent evidence. Here one customer holds 93 of the 804 airtime loans, and a
customer's loans tend to behave alike. We compare how much results vary between customers with what independent loans
would give, and shrink the sample size to match. For airtime, 804 loans give about as much information as 103
independent ones, so the interval is 18.0% to 34.6%, not the 22.5% to 28.5% a simple method would claim.

## Read with care

- Overlapping intervals do not prove that two groups are the same, only that this data cannot tell them apart.
- "New" means the first loan **in this data**. The customer may have borrowed before.
- Several groups are compared, so an occasional difference could appear by chance.
- Retail due dates may not match the real agreement, but 89.4% ran over 30 days late, not just slightly late.
