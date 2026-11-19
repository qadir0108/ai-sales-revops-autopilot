"""AI Sales & RevOps Autopilot design document.  python tools/build_doc.py -> docs/AI-Sales-RevOps-Autopilot-Design.pdf"""

from pathlib import Path

from archdiagrams import build as diagrams
from designdoc import build

ROOT = Path(__file__).resolve().parent.parent
SYSTEMS = {"ENRICHMENT_API_URL": "Enrichment (Apollo-style API)", "SEQUENCER_API_URL": "Sequencer (Instantly / Smartlead)",
           "NEWS_API_URL": "News search", "HTTP": "HubSpot CRM (API)", "postgres": "Postgres: suppression list + audit",
           "gmail": "Gmail (sales inbox)", "vectorStoreQdrant": "Qdrant: approved sales knowledge"}

BEFORE = """
<h2>1. Why this domain</h2>
<p>Sales and lead-generation automation is the largest AI-automation vertical on Upwork right now. A live count of open jobs on 19 November 2026
(Upwork search, hourly + fixed-price) gave:</p>
<table><tr><th>Search on Upwork</th><th>Open jobs</th></tr>
<tr><td>AI automation + lead generation / sales</td><td class=num><b>1,530</b></td></tr>
<tr><td>AI customer-support chatbot automation</td><td class=num>1,243</td></tr>
<tr><td>AI automation + marketing content</td><td class=num>875</td></tr>
<tr><td>AI automation + e-commerce / Shopify</td><td class=num>833</td></tr>
<tr><td>HubSpot + AI automation</td><td class=num>528</td></tr>
<tr><td>AI automation + healthcare</td><td class=num>516</td></tr>
<tr><td>AI voice agents</td><td class=num>571</td></tr>
<tr><td>GTM engineer</td><td class=num>283</td></tr></table>
<p>Upwork's own In-Demand Skills 2026 report shows AI integration up 178% year on year and AI chatbot development up 71%. Its Future Workforce
Index notes that complex AI work earns about 45% more per contract than simple generative work. The work buyers post is "GTM engineering":
enrichment, qualification, personalised outbound, reply handling and CRM hygiene, usually on HubSpot with n8n.</p>
<h2>2. The problem</h2>
<ul><li>Inbound leads wait hours for a reply; hot leads go cold.</li>
<li>Outbound is either generic (low reply rates, domain damage) or hand-researched (slow and expensive).</li>
<li>Replies pile up: opt-outs are missed, which is a compliance risk; interested prospects wait.</li>
<li>CRM data is stale because nobody updates deals after calls; the forecast is guesswork.</li></ul>
<h2>3. The outcome</h2>
<p>Six n8n workflows run the revenue engine end to end with Claude doing the research, writing and classification, and people approving every
customer-facing email, every outbound batch and every deal change. Opt-outs are the one thing automated without approval, because honouring
them only ever reduces contact.</p>
<table><tr><th>Measure</th><th>Typical today</th><th>Target</th></tr>
<tr><td>Inbound speed to lead</td><td>hours</td><td>under 5 minutes for hot leads (AE alert + approved reply)</td></tr>
<tr><td>Outbound personalisation</td><td>template or manual research</td><td>one verified, sourced reason per email; SDR approves the batch</td></tr>
<tr><td>Opt-outs honoured</td><td>manual, sometimes missed</td><td>immediately, by code, across sequencer, CRM and suppression list</td></tr>
<tr><td>CRM after calls</td><td>often not updated</td><td>summary, tasks and a proposed diff after every call; AE confirms</td></tr></table>
<h2>4. Stack</h2>
<table><tr><th>Need</th><th>Tool</th></tr>
<tr><td>CRM</td><td>HubSpot (contacts, deals, meetings, notes, tasks) through n8n's HubSpot app-token credential</td></tr>
<tr><td>Enrichment</td><td>Apollo-style people/company match API (<code>ENRICHMENT_API_URL</code>)</td></tr>
<tr><td>Sending outbound</td><td>Sequencer API (Instantly / Smartlead style, <code>SEQUENCER_API_URL</code>) with warmed domains and its own daily limits</td></tr>
<tr><td>Replies and inbound email</td><td>Gmail (sales inbox) and the sequencer's reply webhook</td></tr>
<tr><td>Compliance and audit</td><td>Postgres: <code>suppression</code> table and <code>audit_log</code></td></tr>
<tr><td>AI</td><td>Claude Opus for research, qualification and writing; Claude Haiku for reply classification; Qdrant for approved sales knowledge</td></tr></table>
"""

WORKFLOWS = {
    "SRAInboundLead01": dict(
        purpose="Turns website, LinkedIn Lead Gen and chat leads into qualified, routed HubSpot records in minutes. Code decides the tier; Claude only scores fit and BANT from evidence.",
        steps=["Three sources are normalised and merged; kill switch <code>SALES_AUTOMATION_PAUSED</code> sends everything to people.",
               "Email validity and consent are checked in code (EU/UK leads need consent); the Postgres suppression list blocks opted-out people and domains before any enrichment.",
               "Phone and card numbers are redacted; text that tries to instruct the AI is quarantined.",
               "Enrichment (title, seniority, company size, industry), then Claude Opus scores fit against the ICP and fills BANT only from evidence.",
               "Tier rules in code: hot (fit ≥ 0.75, decision maker, 50+ employees), warm, cold, disqualified; personal email addresses are never hot.",
               "HubSpot upsert. Hot: deal created, AE alerted in Slack with the brief, and a drafted first reply waits for the AE (1 h) unless <code>AUTONOMY_INBOUND_REPLY=auto</code>. Warm: nurture list. Cold: marked with the reason."],
        n8n="n8n-01-inbound.png"),
    "SRAOutboundSeq01": dict(
        purpose="Each weekday, researches outbound-ready contacts and writes one personalised, sourced email per person. Nothing is sent until an SDR approves the day's batch.",
        steps=["HubSpot search for contacts flagged outbound-ready and not opted out.",
               "Compliance filter in code: suppression list and domains, no contact in the last 90 days, EU/UK only with a documented legitimate-interest basis, daily cap <code>DAILY_SEND_CAP</code> (default 50).",
               "Claude research agent with three read-only tools (company website, recent news, CRM history) writes a first line, subject and 90-word email with evidence URLs and a confidence score. Website text is treated as data.",
               "Claim and content check in code: evidence required, length limit, banned phrases, confidence ≥ 0.5, and an opt-out line added to every email.",
               "SDR approval gate in <code>#sdr-review</code> (4 h) with counts and samples; approved emails go to the sequencer and HubSpot is updated with the evidence."],
        n8n="n8n-02-outbound.png"),
    "SRAReplyHandler1": dict(
        purpose="Handles every reply from the sequencer and the sales inbox. Opt-outs are honoured immediately by code; everything customer-facing waits for a person.",
        steps=["Replies are merged, redacted and screened for prompt injection.",
               "Opt-out rules (unsubscribe, remove me, no thanks...) run before any AI: suppression list, sequencer stop and HubSpot opt-out happen at once.",
               "Claude Haiku classifies the rest: interested, question, not now, out of office, referral, negative, other.",
               "Interested: Claude drafts a reply with the booking link; the AE approves (2 h) before Gmail sends it and a deal is created.",
               "Question: an agent answers only from the approved sales knowledge base (Qdrant); the SDR approves before sending; no prices that are not in the knowledge base.",
               "Out of office pauses the sequence until the return date; referrals create a contact only after the SDR confirms; not-now becomes a dated HubSpot task; negative stops the sequence."],
        n8n="n8n-03-replies.png"),
    "SRAMeetingPrep01": dict(
        purpose="Gives the AE a one-page brief before every meeting and keeps the CRM current after every call, with the AE confirming any change to the deal.",
        steps=["Every 30 minutes: HubSpot meetings starting in the next two hours without a brief; account, contacts, deals, emails and notes are pulled and Claude writes the brief to <code>#ae-briefs</code>.",
               "After a call, the transcript webhook (Gong, Fathom, Zoom...) is redacted; Claude summarises and proposes deal changes with quoted evidence.",
               "Code computes the exact diff against HubSpot; the note and next-step tasks are always added, but stage, amount and close date change only after the AE approves the diff (24 h)."],
        n8n="n8n-04-meetings.png"),
    "SRAPipelineRev01": dict(
        purpose="Monday morning pipeline review: numbers in code, narrative by Claude, delivered to Slack and the head of sales.",
        steps=["Open deals from HubSpot and the last seven days of funnel activity from the audit log.",
               "Pipeline maths in code: total and weighted pipeline, coverage against <code>QUARTER_QUOTA</code>, stalled deals (no change in 14 days), pipeline by source.",
               "Claude writes a 12-line review with next actions; posted to <code>#revenue</code> and emailed."],
        n8n="n8n-05-pipeline.png"),
    "SRAErrorHandler01": dict(purpose="Error workflow for the other five: Slack alert with execution link and an audit row. Sends are never retried automatically."),
}

GOV = """
<table><tr><th>Control</th><th>How it is implemented</th></tr>
<tr><td>Kill switch</td><td><code>SALES_AUTOMATION_PAUSED=true</code> stops inbound automation and outbound batches; people take over.</td></tr>
<tr><td>Consent and suppression</td><td>Checked in code before enrichment or email: suppression list (people and domains), EU/UK consent or documented legitimate interest, 90-day recontact rule.</td></tr>
<tr><td>Opt-outs</td><td>Honoured automatically and immediately in the suppression list, sequencer and HubSpot; every outbound email carries an opt-out line (CAN-SPAM / GDPR / PECR).</td></tr>
<tr><td>Sending limits</td><td>Daily cap in code plus the sequencer's own warm-up limits; no automatic retries of sends.</td></tr>
<tr><td>Human approval</td><td>SDR approves every outbound batch; AE or SDR approves every reply; AE confirms every deal stage, amount or close-date change.</td></tr>
<tr><td>Truthful content</td><td>Every outbound claim needs a source URL; banned-phrase and length checks; answers only from the approved knowledge base.</td></tr>
<tr><td>Untrusted input</td><td>Form text, websites and replies are data: injection screening, quarantine, tools are read-only.</td></tr>
<tr><td>Fail-closed gates</td><td>Slack send-and-wait with time limits; timeout = not approved.</td></tr>
<tr><td>Audit</td><td><code>audit_log</code> row on every path, including hand-offs and opt-outs; error workflow on all flows.</td></tr></table>
"""

AFTER = """
<h2 class="pb">Rollout</h2>
<table><tr><th>Phase</th><th>What runs</th><th>Exit criterion</th></tr>
<tr><td>1. Shadow (2 weeks)</td><td>Inbound scoring and reply classification only; SDRs compare with their own judgement</td><td>Tier and class agree ≥ 85%</td></tr>
<tr><td>2. Assisted outbound</td><td>Daily batches of 20–50 with SDR approval; replies drafted and approved</td><td>Reply rate and bounce rate within targets; zero missed opt-outs</td></tr>
<tr><td>3. Scale</td><td>Raise <code>DAILY_SEND_CAP</code> per warmed domain; optional <code>AUTONOMY_INBOUND_REPLY=auto</code> for hot inbound</td><td>Weekly review of approvals, reply quality and pipeline created</td></tr></table>
<h2>Deployment</h2>
<p>Self-hosted n8n (queue mode) or n8n Cloud; HubSpot private-app token, Gmail OAuth, sequencer API key and enrichment key in n8n credentials;
Postgres for suppression and audit; Qdrant for the approved knowledge base; Claude via the Anthropic API. Environment: <code>ICP_DESCRIPTION</code>,
<code>VALUE_PROP</code>, <code>DAILY_SEND_CAP</code>, <code>EU_LEGITIMATE_INTEREST</code>, <code>BOOKING_LINK</code>, <code>NURTURE_LIST_ID</code>,
<code>OUTBOUND_CAMPAIGN_ID</code>, <code>QUARTER_QUOTA</code>, <code>HEAD_OF_SALES_EMAIL</code>. Workflows import inactive.</p>
"""

if __name__ == "__main__":
    wf = sorted((ROOT / "workflows").glob("*.json"))
    for p in (ROOT / "docs" / "images").glob("arch-*"):
        p.unlink()
    diagrams("AI Sales & RevOps Autopilot", wf, ROOT / "docs" / "images", SYSTEMS, "sales-revops", "HubSpot + sequencer + Postgres")
    build(dict(
        title="AI Sales & RevOps Autopilot", kicker="Design document · n8n + Claude · HubSpot · B2B lead generation and sales",
        subtitle="Inbound qualification, researched outbound, reply handling, meeting prep and pipeline review, with compliance built in and people approving every customer-facing step.",
        disclaimer="Reference design by Kamran Qadir. Job counts from Upwork search on 19 November 2026.",
        out=ROOT / "docs" / "AI-Sales-RevOps-Autopilot-Design.html", images="images", wf_paths=wf, systems=SYSTEMS,
        triggers={"SRAInboundLead01": "Web form, LinkedIn, chat webhooks", "SRAOutboundSeq01": "Weekdays 07:00", "SRAReplyHandler1": "Sequencer + inbox webhooks",
                  "SRAMeetingPrep01": "Every 30 min + transcript webhook", "SRAPipelineRev01": "Mondays 07:00", "SRAErrorHandler01": "Any workflow error"},
        sections_before=BEFORE, workflows=WORKFLOWS, governance=GOV, sections_after=AFTER))
