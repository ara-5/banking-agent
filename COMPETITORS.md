# Competitors and alternatives

What else a UAE lender could use instead of AraSure, checked in December 2026. Each row says how it was checked:
**primary** (the company's own page, read), **secondary** (a news or law-firm summary, read), or **not re-checked**
(seen only in search results). Company claims are their own and were not tested.

| Alternative | What it does | How AraSure differs | Checked |
|---|---|---|---|
| **Doing it by hand** (today's default) | A credit team reads the payslip and the statement and checks the limits | AraSure does the reading, cross-checks and arithmetic, and leaves the decision to the same people | n/a |
| **Ocrolus Detect** | Document analysis for lenders. In October 2026 it added Resistant AI's forensic engine, "adding a further layer of inspection for bank statements, pay stubs, W-2s, and other financial records". Ocrolus says "around 12% of loan applications processed through Ocrolus contain suspicious activity". US-based. | Ocrolus looks for tampering in the file itself (forensics); AraSure checks whether the figures agree and fit UAE limits, and runs on the lender's machine. AraSure has no image or metadata forensics | secondary: [The Paypers, 9 Oct 2026](https://thepaypers.com/fraud-and-fincrime/news/ocrolus-adds-resistant-ai-forensics-to-detect-fraud-tool) |
| **Inscribe** | "A category-defining document fraud detection platform built specifically for lenders"; "combines agentic AI with layered fraud detection to automate and enhance manual review processes"; income verification with employer checks | Same contrast as Ocrolus. Its page does not mention the UAE or running on the lender's own servers | primary: [inscribe.ai, 23 Jun 2026](https://www.inscribe.ai/document-processing/document-verification-for-lenders) |
| **FAB's paperless personal loan** | First Abu Dhabi Bank's journey, "supported by an integration with the Federal Authority for Government Human Resources (FAHR)", "enables real-time salary validation and automated data entry" for "eligible customers within the FAHR-integrated employer network" | For those customers no payslip is needed at all. AraSure serves applicants outside such links, and lenders without such an integration. Its checks could take verified salary data as well as documents (not built) | primary: [bankfab.com, 24 Aug 2026](https://www.bankfab.com/en-ae/about-fab/group/in-the-media/fab-launches-paperless-personal-loan-journey-fahr) |
| **Open finance (Lean, Tarabut)** | The Central Bank's Open Finance Regulation (Circular 7 of 2023, reported as updated by Circular 3 of 2025, in force 10 July 2025) lets licensed providers share customers' bank data. Tarabut announced in-principle approval from the Central Bank on 5 Aug 2025 and describes "customer-permissioned financial data for real-time credit decisions, income verification". Lean reported a similar approval | Bank data shared with the customer's permission could replace an uploaded statement, and the applicant could not edit it. AraSure's checks would still apply to that data. In-principle approval is not a full licence; check their current status | secondary: [Tarabut's release on Open Banking Expo, 5 Aug 2025](https://www.openbankingexpo.com/news/tarabut-secures-in-principle-approval-from-uae-central-bank/); regulation dates from [Pinsent Masons](https://www.pinsentmasons.com/out-law/guides/uae-open-finance), not re-checked word for word; Lean: not re-checked |
| **Al Etihad Credit Bureau** | The UAE credit bureau: existing debts and repayment history | Complements AraSure: today AraSure takes existing debts as the applicant declares them. A bureau check is on the roadmap | n/a (well known; no claim made about its products) |

## What this means for the pitch
- **The risk:** verified data (FAHR links, open finance) may shrink the number of applications that arrive as
  documents. Say so if asked; it is visible to any judge from the banking side.
- **The position:** AraSure is the checking step and the person in the loop, not the document. Today it reads
  documents because that is what most applications still bring; the same limits and audit trail apply to any source.
- **What AraSure does not do** that these products claim to: image and metadata forensics, employer verification,
  and bureau checks.
