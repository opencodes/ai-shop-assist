# Phase 3 guide: agents, multi-agent and MCP

**Weeks 10 to 13 · Steps v0.10 to v0.13 · About 10 hours a week · Ends with the Phase 3 gate**

You already use MCP daily and built a small order server (baseline MCP 3/5), but agents are rated 1/5. In this phase you write the agent loop yourself before you touch a framework. That way you know exactly what a framework does for you, and what it hides.

## Starts from → produces

| Starts from (Phase 2 output) | Produces (Phase 4 input) |
| --- | --- |
| `/ask` with citations (becomes the knowledge agent's tool); the eval CLI; your existing order MCP server | **A multi-agent assistant**: router + triage, knowledge and refunds agents; a hardened **Order MCP** (read) and a new **Returns MCP** (write); human approval and idempotency for refunds; agent evals; a simple web chat. It still trusts every input and uses one service identity. Phase 4 fixes that. |

## Learning outcomes

By the gate you can:
- Explain the agent loop (model → tool call → result → model, until done) and implement it with limits on steps, time and tokens.
- Design tools an LLM can use well: names, descriptions, JSON Schemas, errors the model can recover from.
- Explain MCP's architecture (host, client, server; tools, resources, prompts; stdio vs Streamable HTTP) and build conformant servers.
- Choose between a single agent, a router, handoffs and an orchestrator, and say why.
- Make side-effecting actions safe: idempotency keys, human approval, retries that don't double-charge.
- Evaluate agents on task success, tool accuracy and step count.

## Phase project

ShopAssist's support desk: a customer asks "Where is order 1042?", "Can I return the kettle?", "Refund my shoes". The router sends each to the right agent; the refunds agent processes a return through the Returns MCP, but only after a human approves.

Seed data: add `orders`, `order_items`, `returns` tables to Postgres with about 30 orders for 5 test customers (`shopassist/data/seed-orders.sql`, you write it in week 10).

---

## Week 10 · v0.10 One agent, one tool, your own loop

**Goal:** an agent that decides when to call `getOrder(orderId)`, calls it, and answers from the result, with no framework.

**Concept: tool calling is just structured output plus a loop.** You send the model a list of tools (name, description, JSON Schema for arguments). The model replies either with text or with a tool call (`{name, arguments}`). Your code runs the tool, appends the result as a `tool` message, and calls the model again. Repeat until the model answers in text, or a limit is hit. Things go wrong: the model invents arguments, calls a tool that doesn't exist, or loops. So you validate arguments against the schema, return clear errors, and cap the loop (max steps, max tokens, timeout).

**Day by day**
| Day | Activity |
| --- | --- |
| Mon | Read concept + Ollama tool-calling docs (`tools` in `/api/chat`); Anthropic's "Building effective agents". 5 lines. |
| Tue | Seed orders data; write `getOrder` as a plain function over Postgres. |
| Wed | Drill: on paper, trace the message list for a 2-tool-call conversation. |
| Thu | Build the loop in `agents/core/loop.ts`: schema validation (zod), max 5 steps, retries on malformed calls, structured final answer `{answer, toolCalls}`. |
| Fri | Quiz: tool schemas, why description wording matters, failure modes. |
| Sat | Lab: 20 order questions; log every step; count wrong tool calls; improve the tool description and re-count. |
| Sun | Reflection with your before/after tool-accuracy numbers; submit. |

**Build (v0.10):** `POST /agent {message}` → `{answer, steps:[{tool, args, result}]}`.
**Run it:** `curl -s -X POST localhost:3000/agent -H 'content-type: application/json' -d '{"message":"Where is order 1042?"}'`
**Tests check:** right tool with right arguments; no tool for small talk; loop stops at the step limit; malformed tool calls are retried, not crashed.

## Week 11 · v0.11 MCP servers done properly

**Goal:** move tools out of the agent into MCP servers: harden your Order MCP and build a new Returns MCP with write tools.

**Concept: MCP separates the agent from its tools.** The **host** (your agent service) runs an MCP **client** that connects to **servers**. Servers expose **tools** (actions), **resources** (readable data) and **prompts** (templates). Transport: **stdio** for local processes, **Streamable HTTP** for networked servers. Good tool design: one clear purpose per tool, typed inputs and outputs, errors returned as tool results the model can read ("order not found"), pagination for lists, and read tools kept separate from write tools.

**Day by day**
| Day | Activity |
| --- | --- |
| Mon | Read the MCP spec overview (architecture, lifecycle, tools) and the TypeScript SDK README. |
| Tue | Order MCP: `get_order`, `list_orders(customerId, cursor)` with schemas, errors, pagination, Streamable HTTP. |
| Wed | Drill: test both servers with MCP Inspector; record the JSON-RPC messages for one call. |
| Thu | Returns MCP: `check_return_eligibility`, `create_return`, `issue_refund`. Agent now discovers tools via MCP instead of local functions. |
| Fri | Quiz: MCP primitives, transports, capability negotiation, read vs write tool design. |
| Sat | Lab: break things on purpose (server down, bad arguments, timeout) and make the agent recover gracefully. |
| Sun | ADR-003 "Tool boundaries: which MCP server owns what". Reflection, submit. |

**Build (v0.11):** `mcp-servers/orders` and `mcp-servers/returns`, both on Streamable HTTP; agent uses an MCP client.
**Run it:** `npx @modelcontextprotocol/inspector` against `http://localhost:4001/mcp`.
**Tests check:** MCP initialize/list/call conformance; schema-invalid calls rejected with readable errors; pagination works; the agent recovers when a server is down.

## Week 12 · v0.12 Multi-agent: router, specialists, handoffs

**Goal:** a router plus three agents (triage, knowledge, refunds) that hand over with shared state, a comparison with a framework, and a simple web chat.

**Concept: split by responsibility, not for fun.** Multi-agent helps when tasks need different tools, prompts or permissions; otherwise one agent is simpler and cheaper. Patterns: **router** (classify, then send), **handoff** (agent passes control plus context), **orchestrator-workers** (one plans, others execute). The hard part is **state**: what each agent sees (conversation, order ID, customer) and what it must not see. Frameworks (LangGraph.js graphs, OpenAI Agents SDK handoffs) give you state, retries and tracing, at the cost of abstraction.

**Day by day**
| Day | Activity |
| --- | --- |
| Mon | Read concept; LangGraph.js concepts page and the OpenAI Agents SDK handoffs doc. |
| Tue | Router + triage agent; per-agent prompts, tools and decoding settings (from v0.5). |
| Wed | Drill: draw the state machine for "return request → eligibility → refund". |
| Thu | Knowledge agent (calls `/ask`) and refunds agent (Returns MCP); handoffs carrying shared state. |
| Fri | Quiz: when multi-agent is worth it, state leakage, handoff loops. |
| Sat | Lab: rebuild the router + one agent in a framework; compare lines of code, control, tracing. Build a minimal web chat page. |
| Sun | ADR-004 "Hand-written loop vs framework". Reflection, submit. |

**Build (v0.12):** `/agent` now routes; `apps/web` chat page calls it.
**Tests check:** right agent per scenario (20 scripted conversations); order ID and customer carried across handoffs; no handoff loops.

## Week 13 · v0.13 Reliability: idempotency, approval, agent evals

**Goal:** refunds that can never run twice or without a human's approval, and an eval suite for agents.

**Concept: side effects need guarantees the model can't give.** The model may retry a tool call, or the network may. An **idempotency key** (for example `refund:<orderId>:<returnId>`) makes the second call a no-op that returns the first result. **Human-in-the-loop**: the refund tool creates a *pending* action; an approver accepts or rejects; only then does the money move. **Agent evals** score whole conversations: task success, tool-call accuracy, steps taken, and cost.

**Day by day**
| Day | Activity |
| --- | --- |
| Mon | Read concept; Stripe's idempotency-key design (as a pattern). |
| Tue | Idempotency keys in Returns MCP (stored, unique constraint). |
| Wed | Drill: list every way a refund could run twice; map each to a defence. |
| Thu | Approval flow: pending action, `/approvals` endpoint, agent tells the customer it's awaiting approval. |
| Fri | Quiz: exactly-once vs at-least-once, approval UX, eval metrics for agents. |
| Sat | Lab: extend the eval CLI with 30 agent scenarios; report task success, tool accuracy, average steps. |
| Sun | Prepare for the gate; reflection, submit. |

**Build (v0.13):** `POST /approvals/:id {decision}`; `python -m eval agents`.
**Tests check:** duplicate refund calls produce one refund; no refund without approval; agent eval report generated with thresholds.

---

## Phase 3 gate (exam)

1. **All tests** v0.1 to v0.13 pass; review gaps closed.
2. **Weekend build (practical):** design and build a **warranty-claims agent** (new MCP tool, routing, approval) in one weekend, with tests you write yourself.
3. **Design oral (20 min):** explain your choices: tool boundaries, state, why single vs multi-agent, what fails and how you'd know.
4. **Targets:** agents 3/5 (4 by Phase 6), MCP 4/5. Tag `phase-3-gate`.

## Milestones
- [ ] Week 10: hand-written agent loop with limits
- [ ] Week 11: two conformant MCP servers
- [ ] Week 12: router + three agents + web chat; framework compared
- [ ] Week 13: idempotent, approved refunds; agent evals
- [ ] Optional: start a cloud AI certification (see ROADMAP §5)

## Resources
- Model Context Protocol specification and TypeScript SDK (modelcontextprotocol.io)
- Anthropic, "Building effective agents"
- LangGraph.js docs; OpenAI Agents SDK docs (handoffs, guardrails, tracing)
