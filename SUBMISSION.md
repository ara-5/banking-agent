# AraSure: submission summary

**Entrant:** Athira Anil Kumar. **Category:** Best Business AI Agent. **Code:** this repository and
[BankDoc AI](https://github.com/ara-5/BankDoc-AI), which reads the documents (both MIT licence).

AraSure is a loan pre-screening agent for UAE lenders. In its name, *ara* (‎أرى‎) is Arabic for "I see", and *sure* is as in assure: it looks closely at the documents so the lender can be sure. The agent does the checking; a person does the deciding.

## The problem

Before a UAE bank or finance company lends to a person, someone checks the payslip
and the bank statement: do they belong to the applicant, do they agree with each
other, has anything been altered, and does the loan fit the Central Bank's limits?
Today that is mostly done by hand, document by document. It is slow, and a tired
reviewer can miss an altered balance.

## What the agent does

A loan officer uploads a payslip and a bank statement, with the amount and term
asked for. The agent then:

1. **Reads both documents** on the lender's own machine (OCR and a small local model).
   No document is sent to a cloud service.
2. **Checks them against each other**: same person on both, payslip arithmetic,
   statement balances that add up, and the salary actually arriving in the account.
3. **Stops for a person when something is wrong.** The reviewer sees every value as
   read and can correct a misread value, accept the problem on record, or decline.
4. **Applies the UAE Central Bank's limits for personal loans**: all debt payments at
   most 50% of salary (30% for a loan that runs past retirement), at most 20 times
   salary, at most 48 months. Each check shows its numbers and its source.
5. **Stops for the loan officer**, who approves or declines with a reason. The agent
   never decides on its own. Every step and every person's answer is kept.

## Its parts, and what each stands for

| Part | What it is | Why it is built this way |
|---|---|---|
| Document reader (BankDoc AI) | OCR (RapidOCR with PaddleOCR's English recogniser), a local language model (Llama 3.2 3B through Ollama) that fills in typed fields, and code that checks the sums | The model only copies values off the page. Code turns them into amounts and dates and rejects anything unclear, so a model cannot "fix" a total that does not add up |
| Agent (this repository) | A LangGraph graph: read the documents in parallel, check, review, assess, summarise, decide | Every step is saved, so an application can wait days for a person, survive a restart, and retry from the step that failed |
| Rules ([agent/rules.py](agent/rules.py), [POLICY.md](POLICY.md)) | The UAE limits and the cross-checks, in plain code | Calculations are exact and testable. An earlier version let the model write the summary, and it called a loan within policy "over the limit" |
| Two human pauses | Document review and the officer's decision | The agent prepares; people decide. Accepted problems stay visible to the officer, with who accepted them |
| Web screen | Step-by-step view for the reviewer and the officer, with an audit trail | Everything read from a document is shown as text, never as page code, so a forged document cannot attack the screen |

## Data and safety

- Documents and results stay on the lender's machine. There is no cloud model.
- Payslip and statement text is treated as untrusted: it is only ever displayed, never
  executed, and the language model never sees the lending rules or the decision.
- Every review and decision is recorded with a name and a reason.

## What was measured

All on a laptop (12 CPU threads, a 4 GB GPU), with synthetic documents only.

| Test | Result |
|---|---|
| Automated tests, no model needed | 32 pass (agent), 46 pass (document reader) |
| Live tests with the real OCR and model | 2 of 2 (agent), 4 of 4 (document reader) |
| Clean sample application, end to end in the browser | Reaches the loan officer in about 1 minute once the model is loaded |
| Sample statement with an altered closing balance | Stopped for review: "The last balance is 86967.60, but the closing balance is 96967.60" |
| Same altered statement, corrected by the reviewer | Re-checked and went on, within policy |

## What has not been done

- **Tested only on synthetic documents**, one payslip and one statement layout, in
  English. Real UAE payslips and statements, and Arabic ones, have not been tried.
- **Tampering detection was shown on one example.** It catches balances that do not
  add up; it does not detect a well-made forgery whose numbers are consistent.
- **The limits come from public summaries**, not the Central Bank Rulebook, which
  could not be read automatically. A compliance officer must confirm them
  ([POLICY.md](POLICY.md)).
- **Existing debts are what the applicant declares.** There is no Al Etihad Credit
  Bureau check yet.
- **No time saving has been measured**, because no loan officer has used it yet.
- The first application after start-up is slow (4½ minutes in one test),
  most likely while the models load. There is no login, so it must stay on a closed machine for now.

## Next steps

Sessions with two or three loan officers to measure time per application and what
they trust (plan: [LOAN_OFFICER_STUDY.md](LOAN_OFFICER_STUDY.md)); a test set of real (anonymised, consented)
payslips and statements; Arabic documents; reading existing loan repayments off the statement;
accepting verified salary and bank data (FAHR links, open finance) as well as documents.

How AraSure compares with document-fraud services, FAB's FAHR-linked loans and open finance:
[COMPETITORS.md](COMPETITORS.md).
