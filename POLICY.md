# Lending policy

The agent checks every application against the UAE Central Bank's limits for
personal loans. Each check appears in the assessment with whether it passed, the
numbers behind it, and its source. A person still makes every decision.

> **Confirm before real use.** These limits come from public summaries of the
> rules, checked on 22 December 2026. The rulebook itself
> (rulebook.centralbank.ae) refused automated reading, so the wording below has
> not been checked against it. Have your compliance team confirm each limit, and
> set stricter ones if your institution uses them. A lender may lend less than
> these limits, never more.

| Check | Limit | Setting in [agent/config.py](agent/config.py) | Source |
|---|---|---|---|
| Debt burden | Payments on this loan plus all existing loans and cards at most **50%** of monthly salary and regular income | `max_debt_ratio`, `debt_ratio_income` | [1], [2] |
| Debt burden after retirement | At most **30%** when the loan runs past the applicant's retirement | `retirement_debt_ratio` | [1] |
| Loan size | At most **20 times** monthly salary or total income | `max_salary_multiple` | [1] |
| Term | At most **48 months** | `max_term_months` | [1] |
| Account balance | No negative balance in the statement period | (always on) | The lender's own check, not a Central Bank rule |

## How the agent applies them

- **Income** is the payslip's gross monthly pay, which includes allowances such as
  housing and transport. The sources say "salary" or "salary and regular income";
  a lawyer quoted in [2] describes Circular 29/2011 as "50 per cent of gross
  income". The Central Bank's own wording has not been checked. Set
  `AGENT_DEBT_RATIO_INCOME=net` to use net pay instead.
- **Existing debts** are what the applicant declares (`existing_monthly_debt`). The
  agent does not yet read loan repayments from the bank statement or check the
  Al Etihad Credit Bureau.
- **Retirement**: if the applicant gives `months_to_retirement` and it is shorter
  than the term, the 30% limit applies to the whole loan. That is stricter than
  the rule, which concerns the payments after retirement.
- **Interest** is charged on the reducing balance, as the Central Bank requires.
  The rate (`annual_rate`, 12%) is an example: use your own.
- **Not checked**: post-dated cheques (at most 120% of the loan), early settlement
  fees, car loans (other limits), minimum salary (no longer required), and
  whether the applicant is a UAE national.

## Sources

1. UAE Government portal, *Loans for individuals*, updated 28 October 2026:
   https://u.ae/en/information-and-services/finance-and-investment/Finance/Individual-finance/Loans-for-individuals
   ("a monthly deduction of no more than half the borrower's salary"; "should not
   exceed 20 times' the salary value or the total income of the borrower"; "must
   not exceed 48 months"; after retirement "a deduction of only 30 per cent of the
   income or pension salary"; interest "on basis of the reducing balance").
2. The National, *How a high debt-burden ratio in the UAE can land you in financial
   trouble*, 2 November 2024:
   https://thenationalnews.com/business/money/2024/11/02/how-a-high-debt-burden-ratio-in-the-uae-can-land-you-in-financial-trouble
   (a lawyer quoted there: "Central Bank Circular No 29 of 2011 outlines DBR
   regulations" and deductions "must not exceed 50 per cent of gross income"; the
   article counts "loans, credit card payments and mortgages").
3. The Central Bank Rulebook, Article 2 (Personal Loan), linked from [1]. Not read.
