**Automation Idea: Weekly Recap Generator**

**Objective:**

Create a fully integrated Weekly Recap GPT that generates a structured summary of all meaningful business activity for the past week --- formatted for leadership review, delegation, and client updates.

**Value:**

- Saves time writing summaries

- Surfaces action items

- Reinforces accountability

- Provides a weekly rhythm

**Key Features:**

- Pulls data from multiple tools used in operations (email, calendar, CRM, automation logs, comms)

- Formats into bullet-point recap

- Suggests priorities and stuck items

- Generates 1-paragraph forwardable summary

**MCP Tools & Data Feeds:**

  --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  **Tool**                                                                                                                     **Purpose**                           **Integration Notes**
  ---------------------------------------------------------------------------------------------------------------------------- ------------------------------------- -------------------------------------------------------------
  **Airtable**                                                                                                                 Task & Deal Tracking                  Filter: status = completed within last 7 days

  [[https://airtable.com/developers/web/api/introduction]{.underline}](https://airtable.com/developers/web/api/introduction)                                         

  **Slack or WhatsApp (via Twilio)**                                                                                           Internal notes & chat logs            Tag or label \"#recap\" or use a webhook

  Slack API: [[https://api.slack.com]{.underline}](https://api.slack.com/)                                                                                           

  Twilio WhatsApp: [[https://www.twilio.com/docs/whatsapp]{.underline}](https://www.twilio.com/docs/whatsapp)                                                        

  **n8n**                                                                                                                      Automation events & pipeline status   Use webhook + cron to trigger weekly pull

  [[https://docs.n8n.io]{.underline}](https://docs.n8n.io/)                                                                                                          

  **Google Calendar**                                                                                                          Meetings, pickups, follow-ups         Pull events with attendee: Igor, and eventStatus: confirmed

  [[https://developers.google.com/calendar/api]{.underline}](https://developers.google.com/calendar/api)                                                             

  **Email (Gmail API)**                                                                                                        Activity log of deals/leads           Query threads tagged offer, pickup, follow-up

  [[https://developers.google.com/gmail/api]{.underline}](https://developers.google.com/gmail/api)                                                                   

  **Voice Notes (Whisper/Otter)**                                                                                              Igor\'s brain dumps                   Upload and transcribe notes

  Whisper: [[https://github.com/openai/whisper]{.underline}](https://github.com/openai/whisper)                                                                      

  Otter.ai: [[https://otter.ai]{.underline}](https://otter.ai/)                                                                                                      
  --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

**Build Flow (MVP)**

1.  Use **n8n** to schedule a cron job every Friday 3PM ET

2.  Collect data from each source into structured JSON:

3.  {

4.  \"completed_tasks\": \[\...\],

5.  \"lead_emails\": \[\...\],

6.  \"new_deals\": \[\...\],

7.  \"calendar_events\": \[\...\],

8.  \"voice_notes\": \[\...\],

9.  \"internal_notes\": \[\...\]

10. }

11. Pass JSON to Custom GPT using file upload or API call

12. GPT formats:

    - **What happened**

    - **What's pending**

    - **What needs your attention**

    - **Suggested focus for next week**

    - **Optional 1-paragraph version**

**Status:**

**Backlogged --- build later**\
Prioritize quick wins today. This project can be built out once core automation agents are in place.

Ready to execute when greenlit.
