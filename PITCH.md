# Pitch deck content (draft)

Category: Best Business AI Agent. Judges: an independent jury, investors and industry experts.
Rule for every slide: one idea, one proof. **[TODO]** marks a claim with no evidence yet:
fill it, or cut the claim. Screenshots of every screen can be taken from a sample run.

## 1. Title
**AraSure** (*ara*, ‎أرى‎, is Arabic for "I see"; *sure* as in assure). The loan pre-screening agent for UAE lenders: it reads the
payslip and the bank statement, checks them, and leaves the decision to a person.
Your name, one line about you, the category.

## 2. The problem
A loan officer checks two documents for every personal loan application: are they the
applicant's, do they agree, has anything been altered, does the loan fit the Central
Bank's limits?
- **[TODO: one real description of this work from a loan officer or credit analyst,
  with their permission: how long it takes, what gets missed.]**
- Do not quote application volumes or fraud figures unless you can cite them.

## 3. What the agent does (the loop)
Read → Cross-check → *Person reviews problems* → Apply UAE limits → *Officer decides* → Audit trail.
One diagram. Under it: "It prepares the decision. People make it."

## 4. Live demo (see DEMO_SCRIPT.md)
The clean sample to an approval, then the tampered statement stopped for review.

## 5. Why it can be trusted
- **The model only reads.** Code does every check and calculation; the model cannot
  invent a total that fits.
- **Nothing leaves the lender's machine.** Local OCR and a local model.
- **People decide**, with names and reasons on record. Accepted problems stay visible.
- **UAE limits with sources** on every check (POLICY.md).

## 6. Evidence
Use the table in SUBMISSION.md, "What was measured". Say "synthetic documents" on the slide.
**[TODO: time per application with and without the agent, from 2-3 loan officers.]**

## 7. What it does not do yet
Synthetic documents only, English only, declared debts (no credit bureau check),
limits to be confirmed by compliance, no login. Say it before the judges ask.

## 8. Business model
**[TODO: from conversations with lenders. Candidates to test, not claims: a licence
per lender installed on its own servers, or a price per application screened. Do not
show unit economics you have not checked.]**

## 9. Roadmap to the final
| When | What |
|---|---|
| January | Submit the prototype, this deck and the demo video |
| February to March | Sessions with loan officers; real anonymised documents; Arabic documents |
| April to May | Credit bureau check, reading existing loans from the statement, a login |

## 10. Close
"An agent that does the checking, so a person can do the deciding." Repository link.
