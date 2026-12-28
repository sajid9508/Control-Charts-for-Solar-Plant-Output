# Methods Note: Adjusting the October 2026 Customer Survey

**To:** Board of Directors, Dhoopkiran Mini-Grids  
**From:** Customer Office / Data Science  
**Subject:** Why the draft "63% digital payment" figure was too high, and what the adjusted survey shows

---

## 1. What we did, in plain words

In October 2026, we completed phone interviews with 1,110 unique active customer accounts (after removing 47 dropped calls, 8 repeat calls to the same account, and 8 calls where an interviewer typed electricity units instead of appliance counts).

The people who picked up the phone did not look like our 18,640 active customers as a whole:
- **Location:** 41.7% of respondents were from Bijakhar (near town), compared with 28.0% of all customers. Remote Khairwani made up only 6.1% of respondents vs. 12.8% of customers.
- **Gender:** Only 15.3% of respondents were women account holders, compared with 29.8% on the customer register.
- **Appliances & Age:** Customers with 1–2 appliances (27.7% vs. 45.0%) and customers aged 60+ (6.4% vs. 10.8%) were also under-represented.

To fix this imbalance, we used **raking** (iterative weighting). Every respondent started with a weight of 1, and weights were adjusted step by step until the weighted totals matched the customer register on all four characteristics (block, gender, age band, and appliance band) within 0.1%. Because a few respondents in very rare combinations initially received weights up to 131.5 (35 times the smallest weight), we capped weights at 65 and re-raked. After trimming, weights ranged from **3.33 to 66.24** (max/min ratio **19.9**), and every register margin still matched within **0.09%**.

## 2. Precision: design effect and effective sample size

Giving some respondents larger weights than others reduces statistical precision. Using Kish's formula, our weighting produces a **design effect of 1.60**, which means our 1,110 weighted interviews have the same statistical precision as **693** equally weighted interviews (**effective sample size = 693**). All 95% confidence intervals in our results table use this smaller effective sample size so we do not overstate our certainty.

## 3. What moved most after weighting, and why

| Indicator | Unweighted | Weighted | 95% CI | Change |
| --- | ---: | ---: | --- | ---: |
| Prefer digital payment (bank or UPI) | 62.9% | **55.6%** | 51.9% – 59.4% | −7.3 pp |
| Prefer weekly UPI top-ups | 41.0% | **35.3%** | 31.6% – 38.9% | −5.8 pp |
| Evening supply rated Good / Very good | 43.6% | **40.1%** | 36.4% – 43.9% | −3.5 pp |
| Smartphone owners using UPI | 62.0% | **59.6%** | 55.2% – 63.9% | −2.4 pp |
| Power-cut days in last 30 days (mean) | 1.39 | **1.70** | 1.59 – 1.82 | +0.31 days |
| Would take appliance loan | 48.6% | **50.5%** | 46.7% – 54.3% | +1.8 pp |
| Women: prefer digital payment | 53.3% | **50.6%** | 42.0% – 59.2% | −2.7 pp |

The largest shift was in **digital payment preference**, which fell by **7.3 percentage points** (from 62.9% to 55.6%). Customers in Bijakhar, men, and households with 3+ appliances are much more likely to prefer digital payments and were heavily over-represented in the raw calls. Once remote blocks, women, and smaller 1–2 appliance households are given their proper share, digital preference drops to just over half. By the same logic, **average power-cut days** rose from 1.39 to 1.70 days because remote blocks like Harrabahar and Khairwani experience more outages and had too few raw interviews. Leave-one-out sensitivity checks confirm that **block** is the single weighting variable that moves the estimates most.

## 4. What weighting cannot fix

Weighting can only adjust for groups that appear in the survey. It **cannot fix non-coverage or non-response bias** among customers who could not be reached at all—such as active accounts with no phone number in the register, customers in dead-signal pockets of Harrabahar and Khairwani who never picked up, or women account holders whose phones were held by a husband or son. If those unreached customers differ from the people in the same block/gender/age/appliance group who did answer, weighting will not remove that difference.

## 5. Replacement sentence for the customer newsletter

> "In our October customer survey, **56% of customers** (between 52% and 59% after adjusting to match all Dhoopkiran accounts) said they would like to pay their bill digitally by bank transfer or UPI."
