# AI Sales & RevOps Autopilot: how it works

By [Kamran Qadir](https://kamranqadir.com), software, AI and data consultant and founder of [Transynq](https://transynq.io), a transport management platform. This page explains the reference design in this repository in plain language. The workflows are in [`workflows/`](../workflows), the generator scripts in [`tools/`](../tools), and the quick start is in the [README](../README.md).

## The problem it addresses

B2B sales teams lose time on repeat work: qualifying inbound leads, researching accounts before writing to them, sorting replies, preparing for meetings, updating the CRM and reporting on the pipeline. This design automates that work with n8n workflows and Claude, and keeps people in charge of anything a customer sees or any change to a deal.

## Six workflows

1. **Inbound lead qualification.** A web form, LinkedIn Lead Gen or chat enquiry is checked for consent and suppression, enriched, scored by Claude against the ideal customer profile and BANT, tiered by rules and written to HubSpot. The account executive approves the first reply.
2. **Outbound research and personalised sequences.** A compliance filter and daily send cap run first. A Claude research agent then reads the prospect's website, news and CRM record and drafts a sourced email, which is claim-checked. The SDR approves the daily batch.
3. **Reply handling.** Opt-outs are handled by code immediately. Claude classifies other replies as interested, question, not now, out of office, referral or negative, and people approve the responses.
4. **Meeting prep and CRM update.** A brief is prepared before each meeting. After the call, a summary, tasks and a proposed CRM change are produced, and the account executive confirms stage, amount and close date.
5. **Weekly pipeline review.** The pipeline maths is done in code, Claude writes the narrative, and the result goes to Slack and email.
6. **Error handler.** Sends a Slack alert and writes an audit record. Sends are never retried automatically.

## Safety built into the design

- A kill switch, `SALES_AUTOMATION_PAUSED`, stops the automation.
- Suppression lists, EU/UK consent or documented legitimate interest, a 90-day recontact rule and a daily send cap are enforced in code before any AI or email step.
- Every outbound email has an opt-out line, and every outbound claim needs a source URL.
- Form text, websites and replies are treated as untrusted data, with injection screening and read-only agent tools.
- Approval gates fail closed, and an audit row is written on every path.

## Stack

n8n, HubSpot, Claude, an outbound sequencer (Instantly or Smartlead style API), Gmail, Slack, Postgres for the suppression list and audit log, and Qdrant for approved sales knowledge.

## Using it

Read the [design document](AI-Sales-RevOps-Autopilot-Design.pdf) for the architecture diagrams, gate register and node inventory. If you want something similar built around your own CRM and sales process, see Kamran's consulting pages on [business process automation](https://kamranqadir.com/consulting/ai-automation/business-process-automation), [AI integration and agents](https://kamranqadir.com/consulting/ai-automation/ai-integration-agents) and [CRM implementation and integration](https://kamranqadir.com/consulting/enterprise-systems/crm). His [SalesNexus CRM project](https://kamranqadir.com/projects/salesnexus-crm) shows related CRM work.

## About

Kamran Qadir has 18+ years of experience, is based in Islamabad and works remotely with clients worldwide. More at [kamranqadir.com](https://kamranqadir.com), [transynq.io](https://transynq.io), [LinkedIn](https://www.linkedin.com/in/kamranqadir), [GitHub](https://github.com/qadir0108) and [more repositories](https://qadir0108.github.io/open-source/).

MIT licence. If you reuse this design, a link back to [kamranqadir.com](https://kamranqadir.com) or [transynq.io](https://transynq.io) is appreciated.
