# Demo video script (about 2 minutes)

A narrated recording of this script is [video/demo.mp4](video/demo.mp4); [video/README.md](video/README.md) says how it was made and how to remake it.

Record the screen at http://127.0.0.1:8001/ with BankDoc AI and Ollama running.
**Run one sample application first** so the models are loaded; the first run after
start-up is slow. Cut the waiting time while documents are read, and say on screen
that it was cut ("about one minute, shortened").

| Time | On screen | Voice |
|---|---|---|
| 0:00 | Start screen | "Before a UAE lender gives a personal loan, someone checks the payslip and the bank statement by hand. This agent does that checking, and leaves the decision to a person." |
| 0:12 | Click **Try the sample application**. Step 1 lights up | "A loan officer uploads two documents. The agent reads them here, on this machine: nothing is sent to a cloud service." |
| 0:25 | Reading finishes (cut). Step rail moves to the officer | "It checked that both documents belong to the applicant, that the payslip adds up, that the statement balances, and that the salary really arrived." |
| 0:40 | Officer screen: the four checks | "Then it applies the UAE Central Bank's limits: debt payments at most half of salary, at most twenty times salary, at most forty-eight months. Each line shows the numbers and the source." |
| 0:58 | Type a name and reason, **Approve**. Audit trail | "The officer decides, with a reason. The agent never approves or declines on its own, and every step is on record." |
| 1:08 | **Start another application**, then **Try a tampered bank statement** | "Now the same applicant, but someone has raised the closing balance on the statement by ten thousand dirhams." |
| 1:20 | Review screen: the two problems | "The numbers no longer add up, so the agent stops and asks a person. It does not guess, and it does not let the model invent a total that fits." |
| 1:35 | Point at the values as read and the transactions table | "The reviewer sees every value it read, and can correct a misread number, accept the problem on record, or decline." |
| 1:45 | **Decline**, audit trail | "Declined, with the reason kept." |
| 1:50 | Title card: what it does not do yet | "It has been tested on synthetic documents only, and the next step is real loan officers. The code is open: github.com/ara-5/banking-agent." |

## Before recording

- [ ] `uv run pytest` passes in both repositories.
- [ ] Browser zoom at 110 to 125%, window about 1280 wide, notifications off.
- [ ] Do not show real names or documents. The samples are synthetic.
- [ ] Say what was cut. Judges will try it live.
