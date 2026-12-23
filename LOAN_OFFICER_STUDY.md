# Loan-officer sessions: does AraSure save time, and would they trust it?

The submission says "No time saving has been measured, because no loan officer has used it yet." These sessions are
how to measure it. Two or three people is enough for a first round; say in any write-up that it was a small, early
test.

## Who
Loan officers, credit analysts or underwriters who check personal-loan documents in the UAE, or did so recently.
Ask them as individuals. If they want to mention their employer, or use any of its material, they need their
employer's permission; you do not need it for the session itself, because nothing from the bank is used.

**Never use real customer documents in these sessions**, not even "anonymised" ones they bring along. Customer
financial data is protected; testing on it needs the lender's written approval and its data-protection officer's
sign-off. That is a later, separate step.

## Before you start
- [ ] Both services running and the model warm (see [STAGE.md](STAGE.md), "Thirty minutes before").
- [ ] Print `samples/payslip.png` and `samples/bank_statement_tampered.png`, or have them open as files for task A.
- [ ] A stopwatch and the record sheet below.
- [ ] Consent, read aloud (below), with the answer written down and dated.

## Message to send (edit the brackets)
> Hi [name], I'm building AraSure, an AI agent that pre-screens UAE personal-loan documents (payslip and bank
> statement) and then stops for a loan officer to decide. It is an entry in the Dubai AI Agents Championship.
> Could I have 30 minutes of your time, in person or by video call? You would check one made-up application by hand
> and one with the tool, and tell me what you think. No real customer data is involved, and I will not name you or
> your employer without asking. Thank you, [your name]

## Consent (read aloud)
"Thank you for helping. You will check a made-up loan application, once by hand and once with my tool. All the
documents are synthetic. We are testing the tool, not you. You can stop at any time or skip anything. I will take
notes; [I would like to record the call / I will not record]. I will not name you or your employer in anything I
publish unless you say I may. Is it okay to continue?"

## Session plan (about 30 minutes)
| Min | Step | Notes |
|---|---|---|
| 0-3 | Welcome, consent, their role and how they check documents today | Do not show the tool yet |
| 3-11 | **Task A, by hand:** "Here is an application from Asha Verma for AED 300,000 over 24 months. Check the payslip and the bank statement as you would at work, and tell me what you would do." Give the tampered statement. | Time it. Note whether they find the altered closing balance, and how |
| 11-19 | **Task B, with AraSure:** run **Try the sample application** and let them take the officer's role: read the checks, decide, give a reason | Time from the officer's screen appearing to their decision. Do not count the reading wait; note it separately |
| 19-27 | Questions (below) | Open questions first, ratings second |
| 27-30 | Anything else; may you quote them, and how | |

There is only one synthetic applicant, so task B is easier for having done task A. Say so when you report the
times; a second sample set would fix it.

## Record for each person
| Measure | How |
|---|---|
| Task A time, and did they find the altered balance? | Stopwatch; yes / no / found something else (write it) |
| Task B time at the officer's screen | Stopwatch |
| Anything AraSure showed that they would not trust | Write it verbatim |
| "I would trust these checks enough to rely on them", 1 to 7 | After task B |
| "This would save me time on a typical application", 1 to 7 | After task B |

## Questions
1. How long does a typical personal-loan document check take you today? What takes the longest?
2. What did AraSure get right? What would you need before relying on it?
3. Was anything on the officer's screen unclear, missing or in the wrong place?
4. Which checks do you do that it does not (for example the credit bureau, salary transfer letters, employer lists)?
5. Who in your organisation would decide to buy a tool like this, and what would they compare it with?
6. Would a price per application or a yearly licence be easier for your organisation? (Do not suggest numbers.)

## Reporting honestly
- Report each person's times and answers, not only an average. With three people, say "pattern", not "proof".
- If someone found a problem, put it in the README's limits and fix it before the semi-final.
- Do not invent or simulate participants. If none take part before submission, keep "No time saving has been
  measured" in the summary.
