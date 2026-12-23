# Stage-day checklist

For the semi-final pitch (March 2027) and the Grand Final (first week of May 2027), where finalists
"must present a fully functional, working AI Agent on stage". Written for a solo presenter. Rehearse it twice; the
second run is the one that finds the problems.

AraSure runs entirely on the laptop: BankDoc AI, Ollama and the agent need no internet once the model is pulled, so
the venue Wi-Fi cannot break the demo.

## The day before
- [ ] `uv run pytest` passes in this repository and in BankDoc AI.
- [ ] `ollama list` shows `llama3.2:3b`. If not, `ollama pull llama3.2:3b` while you still have good internet.
- [ ] Start both services (README, "Run it") and run `uv run pytest -m live` once: 2 of 2 should pass.
- [ ] Run the whole demo below on the laptop, on battery and on mains, exactly as on stage.
- [ ] Laptop plugged in, notifications off, screen sleep off, browser zoom set so the back row can read it
  (the demo video used 160%).
- [ ] On a USB stick: `deck/AraSure_pitch.pdf` and `video/demo.mp4`.

## Thirty minutes before
- [ ] `ollama serve` is running. Start BankDoc AI (port 8000), then the agent (port 8001).
- [ ] **Warm the model:** open http://127.0.0.1:8001/ and run **Try the sample application** to the officer's screen.
  The first application after start-up is slow (4½ minutes in one test); later ones take about a minute.
- [ ] Leave that tab open on the start screen. Do not restart the services after warming them.

## The demo, in order (about 4 minutes)
1. **The problem** (slide 2): two documents, checked by hand, for every personal loan.
2. **A clean application:** **Try the sample application**. While it reads (about a minute), go to slide 3 and
   explain the steps: teal is the agent, purple is a person. Back on the laptop: the four checks, each with its
   numbers and its source. Approve with a name and a reason; show the audit trail.
3. **The altered statement:** **Start another application**, then **Try a tampered bank statement**. While it reads,
   say what was changed: the closing balance was raised by AED 10,000. It stops for a person: "The last balance is
   86967.60, but the closing balance is 96967.60". Show the values as read and the transactions table.
4. **The reviewer decides:** decline with a reason, or correct the closing balance to 86967.60 and show it checked
   again and going on within policy.
5. **The limits** (slide 8): synthetic documents only, English only, debts as declared, limits from public
   summaries. Say it before they ask.

## If something breaks
| Symptom | Do this |
|---|---|
| "A step stopped with an error" | BankDoc AI or Ollama is not running. Start it, then press **Retry**: finished steps are kept. |
| Reading takes more than 3 minutes | The model was not warm. Talk through slides 3 and 6 while it finishes; it does finish. |
| Port already in use | `netstat -ano \| findstr :8001` and close that process, or run the agent with `--port 8002`. |
| Everything is down | Play `video/demo.mp4` and talk over it. Say plainly that it is a recording. |
| A judge wants to upload their own document | Only synthetic documents: say why (it is a real person's financial data). Offer the API page at http://127.0.0.1:8001/docs instead. |

## Questions to be ready for
- *How is this different from Ocrolus or Inscribe?* They are document-fraud services for lenders, sold mainly in
  the US. AraSure runs on the lender's own machine, applies the UAE Central Bank's personal-loan limits, and stops
  for a person at every decision. It does not do their pixel and metadata forensics. See [COMPETITORS.md](COMPETITORS.md).
- *Will open finance and FAHR make document uploads unnecessary?* For some applicants, yes: FAB already validates
  salary in real time for customers "within the FAHR-integrated employer network". Uploads remain for applicants
  outside such links. The checks do not care where a figure comes from, so verified data can feed the same rules;
  that is on the roadmap, not built.
- *Can it catch a good forgery?* Not if its numbers are consistent. It catches balances and sums that do not add up,
  a different name, and a salary that never arrived. Say this plainly.
- *What if the model misreads a number?* The sums stop adding up, so it stops for the reviewer, who corrects the
  value; the documents are then checked again.
- *How accurate is it?* Not measured on real documents. It was tested on one synthetic payslip and one statement
  layout, in English.
- *How much time does it save?* Not measured yet. [LOAN_OFFICER_STUDY.md](LOAN_OFFICER_STUDY.md) is the plan.
  Do not quote a figure until it has been run.
- *Who pays?* Slide 9: a licence per lender, or a price per application. Both are hypotheses to test with lenders.
- *Is automating this allowed?* It does not decide; the loan officer does, with a reason on record. The limits must
  be confirmed by a compliance officer against the Central Bank Rulebook ([POLICY.md](POLICY.md)).
