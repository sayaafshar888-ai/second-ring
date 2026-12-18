# Second Ring

An AI follow-up desk for small service companies. It reads each enquiry, drafts the answer and the follow-ups, and **sends nothing until a person approves it**.

Plumbers and roofers miss calls while they work, and the customer phones the next company. Second Ring answers quickly without letting software make promises.

**[Try it in your browser](https://sayaafshar888-ai.github.io/second-ring/)**, no install needed.

![Dashboard](docs/dashboard.png)

## What it does

1. **Reads** the message with a small neural network: emergency, price request, visit, regular service, or not a customer. The dashboard shows the network working.
2. **Drafts** a reply that fits. The text comes from checked templates.
3. **Waits** for a person, who can edit it.
4. **Follows up** after an hour, a day or a week, again with approval.
5. **Stops** as soon as the customer replies or books.

## Safety rules, each with a test

- No message goes out without approval.
- A price or a guarantee is blocked, even if a person types it.
- Words such as "smell gas" or "urgent" always count as an emergency.
- When the network is not sure, the reply asks for details. The message is never dropped.
- No consent means one answer and no follow-ups.
- The same web form sent twice makes one enquiry.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
SECOND_RING_DEMO=1 uvicorn app.main:create_app --factory
```

Open http://localhost:8000. API docs are at `/docs`. Tests: `python -m pytest`.

Without demo mode, set `SECOND_RING_KEY`. Every API call except the health check then needs it in the `X-API-Key` header. The dashboard itself has no sign-in, so it works only in demo mode.

To add an enquiry from a website form, Zapier or n8n:

```bash
curl -X POST localhost:8000/api/leads -H 'Content-Type: application/json' \
  -d '{"name":"Ana Lee","text":"Can someone come tomorrow?","consent":true,"external_id":"form-1042"}'
```

## How well does it read?

| Check | Correct |
|---|---|
| 5-fold cross-validation on the training messages | 165 of 200 |
| Separate test, similar style | 39 of 40 |
| Separate test, short and informal, scored once | 23 of 30 |

The messages were written for this demo, so a real company would need its own data. The last row is the most honest guide, and it is why a person approves every message.

## How it is built

| Part | File |
|---|---|
| Network, templates, checks | `app/engine.py` |
| Approvals, waiting, stopping (SQLite) | `app/store.py` |
| HTTP API (FastAPI) | `app/main.py` |
| Dashboard, plain JavaScript | `web/` |
| Training (NumPy only) | `training/` |

The dashboard also runs without a server. A test checks that the browser and Python give the same answers.

## Not included yet

Real sending (SMS or email), user accounts, and a connection to booking software.

Built by Saya Afshar with AI coding tools. Customers and messages are invented.
