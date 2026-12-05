# AI Sales & RevOps Autopilot

B2B lead generation and sales automation in **6 n8n workflows (131 nodes)**: inbound qualification, researched and personalised outbound, reply handling, meeting prep with CRM updates, and a weekly pipeline review. **Claude** does the research, writing and classification; **people approve every customer-facing email, every outbound batch and every deal change**. Opt-outs are honoured automatically.

Built on HubSpot, an outbound sequencer (Instantly / Smartlead style API), Gmail, Postgres (suppression list + audit) and Qdrant (approved sales knowledge).

![Solution architecture](docs/images/arch-00-sales-revops.png)

| # | Workflow | What it does | Gates |
|---|----------|--------------|-------|
| 1 | Inbound Lead Qualification | Web form, LinkedIn Lead Gen, chat → consent + suppression → enrich → Claude ICP/BANT → tier rules → HubSpot; hot leads alert the AE | AE approves first reply |
| 2 | Outbound Research & Personalised Sequences | Compliance filter + daily cap → Claude research agent (website, news, CRM) → sourced email → claim checks | SDR approves the daily batch |
| 3 | Reply Handling | Opt-outs by code at once; Claude classifies interested / question / not now / OOO / referral / negative | AE approves replies, SDR approves answers and referrals |
| 4 | Meeting Prep & CRM Update | Brief before every meeting; after the call, summary, tasks and a proposed CRM diff | AE confirms stage / amount / close date |
| 5 | Weekly Pipeline Review | Pipeline maths in code, Claude narrative, Slack + email | — |
| 6 | Error Handler | Slack alert + audit; sends never retried automatically | — |

**Design document** (architecture diagram per workflow, n8n screenshots, readable canvas sections, gate register, node inventory): [docs/AI-Sales-RevOps-Autopilot-Design.pdf](docs/AI-Sales-RevOps-Autopilot-Design.pdf)

## Compliance and governance

- Kill switch `SALES_AUTOMATION_PAUSED`.
- Suppression list (people and domains), EU/UK consent or documented legitimate interest, 90-day recontact rule and `DAILY_SEND_CAP`, all in code before any AI or email.
- Opt-out line on every outbound email; opt-out replies update the suppression list, sequencer and HubSpot immediately (CAN-SPAM, GDPR, PECR).
- Every outbound claim needs a source URL; banned phrases and length checked; answers only from the approved knowledge base.
- Form text, websites and replies are untrusted data: injection screening and quarantine, read-only agent tools.
- Slack approval gates fail closed; `audit_log` row on every path.

## Run it

```bash
python tools/build_workflows.py      # workflows/*.json, validated (links, orphans)
python tools/build_doc.py            # diagrams + PDF via headless Chrome
docker cp workflows/<file>.json <n8n>:/tmp/ && docker exec <n8n> n8n import:workflow --input=/tmp/<file>.json
```

Credentials: HubSpot app token, Gmail OAuth2, Slack, Anthropic, Postgres, Qdrant, OpenAI embeddings, sequencer and enrichment API keys (header auth). Environment: `ICP_DESCRIPTION`, `VALUE_PROP`, `DAILY_SEND_CAP`, `EU_LEGITIMATE_INTEREST`, `BOOKING_LINK`, `NURTURE_LIST_ID`, `OUTBOUND_CAMPAIGN_ID`, `QUARTER_QUOTA`, `HEAD_OF_SALES_EMAIL`, `ENRICHMENT_API_URL`, `SEQUENCER_API_URL`, `NEWS_API_URL`. Workflows import inactive.

Reference design by Kamran Qadir. MIT licence.

---

## About the author

**Kamran Qadir** is a software, AI and data consultant and the founder of [Transynq](https://transynq.io), a transport management system.

- [AI integration and automation consulting](https://kamranqadir.com/consulting/ai-automation)
- [CRM implementation and integration consulting](https://kamranqadir.com/consulting/enterprise-systems/crm)

[kamranqadir.com](https://kamranqadir.com) · [More repositories](https://qadir0108.github.io/open-source/) · [LinkedIn](https://www.linkedin.com/in/kamranqadir)
