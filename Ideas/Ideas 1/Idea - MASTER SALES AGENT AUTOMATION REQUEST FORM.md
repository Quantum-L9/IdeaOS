**🟦 MASTER SALES AGENT AUTOMATION REQUEST FORM (n8n Enterprise Edition)**

**1. Purpose & Scope**

**🟨 Sticky: PURPOSE**

- What is the core goal of your sales agent?\
  (e.g., inbound qualification, outbound prospecting, nurture, full-cycle sales)

- Define the **ideal outcome** for each interaction.

- Specify if this agent is **standalone** or part of a larger sales workflow suite.

**2. Trigger & Input**

**🟦 Sticky: TRIGGER**

- How is this agent triggered?

  - Webhook (default: reusable for other workflows)

  - CRM event

  - Manual start

- **Payload schema**:

  - Prospect info (name, contact, company, lead source)

  - Context (campaign, referral, etc.)

  - Custom data fields

**3. Knowledge Base Integration**

**🟧 Sticky: SALES KNOWLEDGE BASE**

- **Source**: Supabase (required for enterprise); specify fallback if unavailable.

- **Schema**:

  - ID

  - Type (playbook, script, FAQ, objection, case study, product sheet)

  - Category (qualification, objection, closing, product, etc.)

  - Content (markdown/text)

  - Last updated/version

- **Retrieval method**:

  - Semantic search

  - Keyword/structured query

  - Both

- **Update cadence/versioning**:

  - Nightly sync

  - Manual update

  - On-demand

- **Compliance/Access Controls**:

  - Restricted by team/role

  - Open

**4. Conversation Memory & State**

**🟩 Sticky: MEMORY & CONTEXT**

- **Where will conversation state be managed?**

  - Supabase table (recommended)

  - In-memory (ephemeral)

  - Other: \_\_\_\_\_\_\_\_\_\_\_

- **Memory window/context length**:

  - Last N interactions

  - Entire thread

  - Custom: \_\_\_\_\_\_\_\_\_\_\_

- **Retention policy**:

  - Delete after X days

  - Archive to Supabase

  - Manual purge

**5. Agent Persona, Tone, & Prompt Controls**

**🟦 Sticky: AGENT PERSONA/TONE**

- **Agent persona description**:

  - (e.g., "Trusted sales advisor, consultative, persistent but not pushy")

- **Tone/style**:

  - Formal

  - Friendly

  - Expert

  - Other: \_\_\_\_\_\_\_\_\_\_\_

- **Escalation logic**:

  - Escalate after X failed attempts

  - Escalate on explicit negative sentiment

  - Manual override

**6. Channels & Tooling**

**🟧 Sticky: TOOLS/INTEGRATIONS**

- **Communication channels**:

  - WhatsApp (Twilio)

  - SMS (Twilio)

  - Email

  - Voice (Vapi + ElevenLabs)

  - Other: \_\_\_\_\_\_\_\_\_\_\_

- **Required API connections**:

  - OpenAI (GPT-4o, others)

  - Supabase

  - Twilio

  - Vapi / ElevenLabs

  - CRM (optional)

  - Other: \_\_\_\_\_\_\_\_\_\_\_

- **Additional tools**:

  - Scheduling (Calendly, etc.)

  - Meeting links

  - Lead scoring/qualification

**7. Qualification, Objection Handling & Scripts**

**🟩 Sticky: SALES FLOW & FRAMEWORKS**

- **Framework(s) to use**:

  - BANT

  - MEDDIC

  - SPIN

  - Custom: \_\_\_\_\_\_\_\_\_\_\_

- **Objection handling**:

  - Always use KB

  - Fallback to default script

- **Custom scripts/training material**:

  - Attach or specify location

**8. Error Handling, Compliance & Escalation**

**🟥 Sticky: ERRORS & COMPLIANCE**

- **Error handling**:

  - All errors trigger WhatsApp alert to dev (980-266-9595 via Twilio)

  - Retry logic (max attempts: \_\_\_)

  - Fallback to default message on failure

- **PII/Compliance controls**:

  - Mask PII in logs

  - Consent required before outreach

  - Opt-out flow for recipients

- **Escalation rules**:

  - Manual review after repeated fails

  - Automatic escalation on critical errors

**9. Logging, Metrics & Reporting**

**🟫 Sticky: LOGGING & ANALYTICS**

- **What to log:**

  - Full transcripts

  - All agent decisions/reasoning

  - Key metrics (response times, conversion, objections handled, escalations)

  - Audit trail for compliance

- **Storage**:

  - Supabase (default, enterprise)

  - Other: \_\_\_\_\_\_\_\_\_\_\_

- **Reporting frequency**:

  - Real-time dashboard

  - Daily/weekly reports

  - Export for BI tools

**10. Testing & Deployment**

**🟦 Sticky: TESTING & QA**

- **Test mode enabled?**

  - Yes (simulate interactions and log outcomes)

  - No (go live)

- **Validation required before deployment?**

  - Automated validation node(s)

  - Manual approval

- **Sample payloads to test:**

  - Provided

  - Use defaults

**11. Setup Instructions**

**🟩 Sticky: SETUP & CUSTOMIZATION**

- **Credential setup required?**

  - Yes (all APIs must be in n8n credential manager)

  - No (already configured)

- **Custom branding/notes:**

  - Yes (attach below)

  - No

- **Special instructions/considerations:**

  - (e.g., compliance, region-specific messaging, custom alerts)

**1. Purpose & Scope**

- Outbound qualification for plastic recycling company, goal: qualify lead by finding out if they recycle plastic, what types, in what quantities and if they have a truckload of material ready or coming up.

**2. Trigger & Input**

- Webhook from CRM, payload: name, email, company, lead source, notes.

**3. Knowledge Base Integration**

- Supabase, semantic search, nightly update, restricted by sales team, versioning enabled.

**4. Conversation Memory & State**

- Supabase table, last 10 messages, archived after 30 days.

**5. Agent Persona, Tone, & Prompt Controls**

- Persona: "Expert Sales Person"; Tone: friendly/expert; Escalate after 2 fails or explicit request.

**6. Channels & Tooling**

- WhatsApp/Twilio, OpenAI GPT-4o, Supabase, scheduling integration.

**7. Qualification, Objection Handling & Scripts**

- Use MEDDIC, fallback to default if KB unavailable, attach latest scripts.

**8. Error Handling, Compliance & Escalation**

- Retry up to 3 times, log/mask PII, consent required, auto escalate after 2 fails.

**9. Logging, Metrics & Reporting**

- Log transcripts, decisions, all metrics, store in Supabase, daily BI export.

**10. Testing & Deployment**

- Test mode enabled, automated validation, sample payloads provided.

**11. Setup Instructions**

- Add all credentials, use agency branding, note GDPR compliance.
