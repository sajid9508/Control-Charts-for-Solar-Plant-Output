# Fieldwork log: customer phone survey, 5 to 24 October 2026

Dhoopkiran Mini-Grids (fictional), customer office. Written by the survey supervisor.

## How the survey was run

- **Who we called.** Every active customer account with a phone number in the register. "Active" means the account paid a bill or bought a top-up at least once in the 90 days to 30 Sep 2026. Customers were called up to three times before we gave up.
- **Who answered.** Not everyone picks up. Customers in Bijakhar (near the town) were the easiest to reach. Many customers in Harrabahar and Khairwani have weak signal. Women account holders often said the phone belongs to their husband or son and asked us to call back later.
- **Interviewers.** Eight interviewers, INT-01 to INT-08, working from the customer office. No calls on Sundays.
- **The register.** `customer_register_margins.csv` gives the number of active accounts on 30 Sep 2026 by block, gender of the account holder, age band and appliance band. The appliance count comes from the load check done at every connection and updated at the yearly meter inspection. The customer office cannot share the full register (it holds names and phone numbers), only these totals.

## Things that went wrong

1. **Partial interviews.** Some calls dropped after Q1 and could not be finished. These rows have `status = partial`. Only complete interviews count in the results.
2. **Customers called twice.** 23 customers were on the call list twice because the register had two phone numbers for their account. Some of them were interviewed twice. Use the later complete interview for each account.
3. **Block names.** The block drop-down in the data-entry sheet was broken for the first week, so block names were typed by hand. Expect different spellings.
4. **INT-06, 9 and 10 October.** On these two days INT-06 typed the monthly units (kWh) from the customer's last bill in the appliances box, instead of the number of appliances. We cannot recover the real appliance count for those calls. Do not guess it from the units.
5. **Q5 skip.** Q5 should be asked only of smartphone owners. A few interviewers asked it of everyone for a short time.
6. **Power-cut days.** A few answers to Q3 were typed wrongly. The question covers the last 30 days, so no answer can be above 30.

## What the board wants

The board meets in December and wants numbers it can quote:

- What share of customers want a digital way to pay (bank transfer or UPI)? What share want weekly UPI top-ups?
- How do customers rate the evening supply?
- On how many evenings a month does the power go off for more than an hour?
- How many customers would take an interest-free appliance loan?
- Of customers with a smartphone, how many already use UPI?
- Is the payment answer different for women account holders?

The billing manager has already put the raw percentage for the first question in a draft newsletter. The customer office would like to know whether that raw number can be trusted.
