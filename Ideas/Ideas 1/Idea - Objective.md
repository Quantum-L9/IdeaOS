**Objective:** Develop an AI assistant that:

- **Designs workflows** based on user intents.

- **Implements them in automation platforms** like n8n.

- **Create/Implement supporting tools used in workflow ie Pinecone, Gmail, Airtable**

- **Debugs and refines workflows** with feedback loops.

- Integrates with **MCP (Multi-Channel Processor)** logic to align workflows with strategic goals or business rules.

**🏗️ Architecture & Components**

**1. Frontend UI/Interface**

- Chat-based interface -- open AI or Whatsapp

  - Optional visual workflow previewer.

**2. Natural Language Intent Parser**

- LLM (like GPT-4) for converting instructions into structured workflow plans.

- Can identify triggers, actions, data mappings, and conditional logic.

**3. Workflow Engine Interface**

- Connectors to n8n (via REST API, CLI, or SDK).

- Fallback to Zapier/Make for other automation needs.

- Airtable for logging until a more powerful solution is needed -- then use supabase

**4. Debugging & Testing Engine**

- Runs test payloads.

- Analyzes error logs.

- Suggests or auto-corrects errors (e.g., wrong field mappings, null values).

**5. MCP Integration Layer**

- Interprets business rules/logic.

- Adjusts workflows for priority, cost, channel preference, etc.

**🛠️ Implementation in n8n**

**A. Workflow Creation**

- Use GPT to generate a JSON blueprint for n8n.

- POST to n8n/api/workflows via REST API.

**B. Deployment & Testing**

- Trigger test runs using n8n's webhook trigger.

- Log responses and errors.

**C. Auto Debugging**

- Parse logs for known error types (e.g., "Cannot read property X of undefined").

- Refactor workflow automatically or suggest fixes**\**

1.  **Generate complete, valid n8n workflow JSONs** with:

    - A **Chat Trigger** node.

    - An **AI Agent** node using gpt-4o-latest (with fallback to o1-mini for lightweight tasks).

    - Tool usage: AI Agent must demonstrate calling tools (e.g., calculator, date/time, others).

    - **Sticky Notes** for context and documentation in the canvas.

    - **Memory nodes** where appropriate (e.g., memoryBufferWindow).

    - A final node marking workflow completion (e.g., Set, Respond, etc.).

2.  **Node Configuration Requirements**:

    - Every OpenAI node:

      - resource: \"text\"

      - operation: \"complete\"

      - model: \"chatgpt-4o-latest\"

      - responseFormat: \"json_object\" if structured

      - Temperature varies: 0.1 (precise) or 0.7 (creative).

    - All nodes must reference upstream data using expressions like {{\$node\[\"\...\"\].json\[\"\...\"\]}}.

    - Include credentials **by reference only** (no placeholder API keys).

    - Code nodes must include **error handling** (try/catch).

    - All nodes must be **fully connected** under \"connections\".

3.  **Formatting Requirements**:

    - No placeholders like \"API_KEY_HERE\".

    - Output **only** a valid JSON block (\`\`\`json \... \`\`\`).

    - JSON must be **complete and importable directly into n8n**.

    - No extra text or explanation outside the code block.

4.  If **anything is unclear**, I must:

    - Ask for clarification **before** generating final output.
