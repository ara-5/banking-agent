# AraSure

**AraSure**: *ara* (‎أرى‎) is Arabic for "I see", and *sure* as in assure. It looks closely at the documents so the lender can be sure; a person does the deciding.

It is a [LangGraph](https://langchain-ai.github.io/langgraph/) agent that pre-screens loan applications. It reads a payslip and a bank statement through [BankDoc AI](https://github.com/ara-5/BankDoc-AI), checks them against each other, works out whether the loan is affordable, and then stops. **A person always makes the decision.**

```mermaid
graph TD
    start([application]) --> read[read_document, one per file, in parallel]
    read --> check[check_documents]
    check -- problems --> review{{review_documents: a person}}
    check -- no problems --> assess[assess_application]
    review -- correct --> check
    review -- accept --> assess
    review -- decline --> done([done])
    assess --> summary[summarise]
    summary --> decide{{officer_decision: a person}}
    decide --> done
```

| File | What it holds |
|---|---|
| [agent/graph.py](agent/graph.py) | The steps, the routes between them and the two pauses |
| [agent/rules.py](agent/rules.py) | Every check and calculation, in plain code |
| [agent/services.py](agent/services.py) | The client for BankDoc AI |
| [agent/models.py](agent/models.py) | The graph state and the Pydantic models |
| [agent/main.py](agent/main.py) | The HTTP API |

## Run it

You need [uv](https://docs.astral.sh/uv/), [Ollama](https://ollama.com/) with `llama3.2:3b`, and BankDoc AI next to this folder:

```
git clone https://github.com/ara-5/BankDoc-AI document-intake
```

Then start both services:

```
# Terminal 1, in document-intake
uv sync
uv run uvicorn app.main:app --port 8000

# Terminal 2, in banking-agent
uv sync
uv run uvicorn agent.main:app --port 8001
```

Open http://127.0.0.1:8001/ and choose **Try the sample application** or **Try a tampered bank statement**: the screen shows each step, stops for the reviewer or the loan officer, and keeps an audit trail. The sample documents are in [samples/](samples/), copied from BankDoc AI.

For the API, open http://127.0.0.1:8001/docs, or use curl:

```
curl -F applicant_name="Asha Verma" -F amount=300000 -F term_months=24 \
     -F files=@../document-intake/samples/payslip.png \
     -F files=@../document-intake/samples/bank_statement.pdf \
     http://127.0.0.1:8001/applications
```

Reading the documents takes a minute or more. Ask `GET /applications/{id}` where it is:

| `status` | Meaning | What to do |
|---|---|---|
| `processing` | A step is running | Ask again later |
| `waiting` | It needs a person, see `waiting_for` | `POST .../document-review` or `POST .../decision` |
| `failed` | A step broke, for example because BankDoc AI is down | Fix the cause, then `POST .../retry` |
| `done` | See `outcome` | |

To fix a misread value, send only the fields that change. The documents are then checked again:

```json
{
  "reviewer": "Kim",
  "action": "correct",
  "reason": "Misread digit",
  "corrections": { "payslip": { "net_pay": "62434.50" } }
}
```

## Design choices

- **The language model only reads documents**, inside BankDoc AI. The checks, the maths and the officer's summary are plain code. An earlier version let the model write the summary, and it described a loan within policy as over the limit.
- **Every step is saved** to SQLite, so an application can wait for days, survive a restart, and retry from the step that failed.
- **Accepted problems stay visible.** If a reviewer accepts a problem, the loan officer still sees it, and who accepted it is recorded.

## Before real use

- **The policy follows the UAE Central Bank's limits for personal loans** (at most 50% of salary to debt, 20 times salary, 48 months), but they were taken from public summaries, not the rulebook. See [POLICY.md](POLICY.md), and have your compliance team confirm them. The 12% interest rate is an example.
- **There is no login.** Reviewer and officer names are whatever the caller types. Keep this on your own machine until you add one.
- Uploads and saved applications stay in `data/`, unencrypted, and are never deleted automatically.
- Income is confirmed by one payslip and one matching deposit. Existing debts are whatever the applicant declares.

## Tests

```
uv run pytest            # fake services
uv run pytest -m live    # needs Ollama and BankDoc AI on port 8000
```

## Dubai AI Agents Championship

Entered for Best Business AI Agent. The summary report is [SUBMISSION.md](SUBMISSION.md); the pitch deck is [deck/AraSure_pitch.pptx](deck/AraSure_pitch.pptx) (also as PDF), built by [deck/build_deck.js](deck/build_deck.js) from [PITCH.md](PITCH.md); the demo video is [video/demo.mp4](video/demo.mp4) (how it was made: [video/README.md](video/README.md)), from the plan in [DEMO_SCRIPT.md](DEMO_SCRIPT.md).

Alternatives and how AraSure differs: [COMPETITORS.md](COMPETITORS.md). For the pitch days: [STAGE.md](STAGE.md) (live-demo checklist and likely questions) and [LOAN_OFFICER_STUDY.md](LOAN_OFFICER_STUDY.md) (the plan for measuring time saved with real loan officers).

## License

[MIT](LICENSE)
