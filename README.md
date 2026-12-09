# AI Sales & RevOps Autopilot

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![n8n workflows](https://img.shields.io/badge/n8n-6%20workflows-ea4b71)](#what-is-in-the-box)
[![HubSpot](https://img.shields.io/badge/CRM-HubSpot-ff7a59)](https://kamranqadir.com/consulting/enterprise-systems/crm)

**By [Kamran Qadir](https://kamranqadir.com), software, AI and data consultant and founder of [Transynq](https://transynq.io), a transport management platform.** [Sales and RevOps automation consulting](https://kamranqadir.com/consulting/ai-automation/business-process-automation) | [AI integration and agents](https://kamranqadir.com/consulting/ai-automation/ai-integration-agents) | [CRM consulting](https://kamranqadir.com/consulting/enterprise-systems/crm) | [SalesNexus CRM project](https://kamranqadir.com/projects/salesnexus-crm)

**Contents:** [Workflows](#what-is-in-the-box) | [Compliance and governance](#compliance-and-governance) | [Run it](#run-it) | [Overview page](docs/overview.md) | [FAQ](#faq) | [About the author and Transynq](#about-the-author-and-transynq) | [Related guides and services](#related-guides-and-services) | [Licence](#licence)

B2B lead generation and sales automation in **6 n8n workflows (131 nodes)**: inbound qualification, researched and personalised outbound, reply handling, meeting prep with CRM updates, and a weekly pipeline review. **Claude** does the research, writing and classification; **people approve every customer-facing email, every outbound batch and every deal change**. Opt-outs are honoured automatically.

Built on HubSpot, an outbound sequencer (Instantly / Smartlead style API), Gmail, Postgres (suppression list + audit) and Qdrant (approved sales knowledge).

<a id="what-is-in-the-box"></a>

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

Reference design by [Kamran Qadir](https://kamranqadir.com). MIT licence. A plain-language walkthrough is in [docs/overview.md](docs/overview.md).

---

## FAQ

### What is the AI Sales & RevOps Autopilot?

It is a reference design for B2B lead generation and sales automation, built as 6 n8n workflows with 131 nodes. Claude does the research, writing and classification, while people approve every customer-facing email, every outbound batch and every deal change. It covers inbound qualification, personalised outbound, reply handling, meeting prep with CRM updates, and a weekly pipeline review.

### How does an AI sales automation workflow like this work?

Each workflow runs in n8n and ends at a human approval gate. For example, an inbound lead is checked for consent and suppression, enriched, scored by Claude against the ICP and BANT, tiered by rules and written to HubSpot, and the account executive approves the first reply. Outbound follows the same pattern: a compliance filter and daily cap, a Claude research agent, a sourced email and claim checks, then SDR approval of the daily batch.

### Which tools does it use?

It is built on n8n, HubSpot, Claude, an outbound sequencer (Instantly or Smartlead style API), Gmail, Slack, Postgres for the suppression list and audit log, and Qdrant for approved sales knowledge. Credentials needed are listed in [Run it](#run-it). See the [sales and RevOps automation consulting page](https://kamranqadir.com/consulting/ai-automation/business-process-automation) for how this kind of automation is delivered.

### How does it stay safe and compliant?

The checks that matter run in code before any AI or email: a kill switch (`SALES_AUTOMATION_PAUSED`), a suppression list for people and domains, EU/UK consent or documented legitimate interest, a 90-day recontact rule and a daily send cap. Every outbound email carries an opt-out line, opt-out replies update the suppression list, sequencer and HubSpot at once, and every outbound claim needs a source URL. Form text, websites and replies are treated as untrusted data with injection screening and read-only agent tools.

### Does the AI send emails on its own?

No. Customer-facing emails, outbound batches and CRM deal changes (stage, amount, close date) each need a person's approval in Slack. The approval gates fail closed, sends are never retried automatically after an error, and an `audit_log` row is written on every path.

### How do I run it?

Run `python tools/build_workflows.py` to generate and validate the workflow JSON, then import each file into n8n with `n8n import:workflow`. Workflows import inactive, so you add credentials and set the environment variables (such as `ICP_DESCRIPTION`, `VALUE_PROP` and `DAILY_SEND_CAP`) before activating them. The [Run it](#run-it) section has the full commands and list.

### Can it be adapted to my CRM and sales process?

The workflows are generated by a build script, and the ideal customer profile, value proposition, send cap and campaign settings are environment variables, so the sales logic is configurable. This design targets HubSpot; connecting a different CRM is an integration task. Kamran Qadir offers [CRM implementation and integration consulting](https://kamranqadir.com/consulting/enterprise-systems/crm) and [system and API integration consulting](https://kamranqadir.com/consulting/enterprise-systems/system-integration).

### Who can build something like this for me?

Kamran Qadir, an independent software, AI and data consultant, works remotely with clients worldwide. Start with the [AI integration and agents](https://kamranqadir.com/consulting/ai-automation/ai-integration-agents) and [business process automation](https://kamranqadir.com/consulting/ai-automation/business-process-automation) pages, or see his [SalesNexus CRM project](https://kamranqadir.com/projects/salesnexus-crm).

---

## About the author and Transynq

**Kamran Qadir** is a software, AI and data consultant with 18+ years of experience, based in Islamabad and working remotely with clients worldwide. He is the founder of **[Transynq](https://transynq.io)**, a transport management system and platform he is building.

- Website and consulting services: [kamranqadir.com](https://kamranqadir.com)
- Transport management platform: [transynq.io](https://transynq.io)
- Transynq MCP server (26 read-only tools): [project page](https://kamranqadir.com/projects/transynq-mcp-server)
- [AI integration and automation consulting](https://kamranqadir.com/consulting/ai-automation)
- [CRM implementation and integration consulting](https://kamranqadir.com/consulting/enterprise-systems/crm)
- LinkedIn: [linkedin.com/in/kamranqadir](https://www.linkedin.com/in/kamranqadir)
- GitHub: [@qadir0108](https://github.com/qadir0108)
- [More repositories](https://qadir0108.github.io/open-source/)

## Related guides and services

- [Business process automation consulting](https://kamranqadir.com/consulting/ai-automation/business-process-automation)
- [AI integration and agents consulting](https://kamranqadir.com/consulting/ai-automation/ai-integration-agents)
- [CRM implementation and integration consulting](https://kamranqadir.com/consulting/enterprise-systems/crm)
- [System and API integration consulting](https://kamranqadir.com/consulting/enterprise-systems/system-integration)
- [SalesNexus CRM project](https://kamranqadir.com/projects/salesnexus-crm)
- [MCP server development consulting](https://kamranqadir.com/consulting/ai-automation/mcp-server-development)
- [What Is an MCP Server?](https://kamranqadir.com/insights/what-is-an-mcp-server)
- [Transynq MCP server project](https://kamranqadir.com/projects/transynq-mcp-server)

## Licence

MIT. Copyright (c) 2026 [Kamran Qadir](https://kamranqadir.com). See [LICENSE](LICENSE). If you reuse this design in an article, talk or product, a link back to [kamranqadir.com](https://kamranqadir.com) or [transynq.io](https://transynq.io) is appreciated.
