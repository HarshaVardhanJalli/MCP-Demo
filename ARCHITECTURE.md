# MCP Architecture — How It All Works

This document explains the Model Context Protocol from first principles.
After reading this, you'll understand what's happening at every layer.

---

## 1. The Problem MCP Solves

Before MCP, if you wanted Claude (or any LLM) to use an external tool, every integration was bespoke:

```
App A ──── custom API ──── Tool 1
App B ──── custom API ──── Tool 2
App C ──── custom API ──── Tool 3
```

Each app had to know exactly how to talk to each tool. N apps × M tools = N×M custom integrations. Hard to maintain, impossible to reuse.

MCP introduces a standard protocol layer:

```
App A ──┐
App B ──┼──── MCP Protocol ──── Tool Server 1
App C ──┘                  └─── Tool Server 2
```

Now any MCP-compatible host can work with any MCP server without custom code.

---

## 2. The Three Actors

```
┌─────────────────────────────────────────────────────────┐
│                      MCP HOST                           │
│  (Claude Desktop, Cursor, your custom app...)           │
│                                                         │
│   ┌──────────┐     ┌──────────────────────────────┐    │
│   │   LLM    │────▶│        MCP Client            │    │
│   │ (Claude) │◀────│  (manages server connections) │    │
│   └──────────┘     └──────────────┬───────────────┘    │
└──────────────────────────────────┬┘                     │
                                   │  (MCP Protocol)      │
                                   ▼                       │
                         ┌─────────────────┐              │
                         │   MCP SERVER    │              │
                         │  (your code!)   │              │
                         │                 │              │
                         │  Tools          │              │
                         │  Resources      │              │
                         │  Prompts        │              │
                         └─────────────────┘              │
```

- **Host**: The application (e.g., Claude Desktop). Contains both the LLM and the MCP client.
- **Client**: The part of the host that speaks MCP. Each server gets its own client instance.
- **Server**: Your code. Exposes tools/resources/prompts. Knows nothing about the LLM.

The LLM and the server **never talk directly**. The client is the intermediary.

---

## 3. Transport Layer

MCP is transport-agnostic. The protocol (JSON-RPC messages) can run over:

### stdio (standard input/output)
```
Host Process
│
├── spawns ──▶  Server Process
│               │
│◀── stdout ────┤  JSON messages
│                │
└── stdin ──────▶│  JSON messages
```

Used for: local tools, CLI integrations, Claude Desktop config.
Advantage: simple, no networking, server runs as a subprocess.

### HTTP + SSE (Server-Sent Events)
```
MCP Client ──── HTTP POST ────▶ MCP Server
               ◀── SSE stream ──
```

Used for: remote servers, shared infrastructure, web services.
Advantage: server can be on a different machine, multiple clients.

**This demo uses stdio** because it requires no network setup.

---

## 4. The Protocol: JSON-RPC 2.0

MCP messages are JSON-RPC 2.0. Every message is a JSON object on a single line.

### Request (client → server)
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "calculator",
    "arguments": { "operation": "add", "a": 3, "b": 4 }
  }
}
```

### Response (server → client)
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "content": [{ "type": "text", "text": "3 add 4 = 7" }],
    "isError": false
  }
}
```

### Notification (no response expected)
```json
{
  "jsonrpc": "2.0",
  "method": "initialized"
}
```

The `id` field links requests to responses. Notifications have no `id`.

---

## 5. The Connection Lifecycle

```
CLIENT                              SERVER
  │                                    │
  │──── initialize ──────────────────▶│
  │     {protocolVersion, capabilities}│
  │                                    │
  │◀─── initialize response ───────────│
  │     {capabilities, serverInfo}     │
  │                                    │
  │──── initialized (notification) ──▶│
  │     (handshake complete)           │
  │                                    │
  │    ~~~~ normal operation ~~~~      │
  │                                    │
  │──── tools/list ─────────────────▶ │
  │◀─── tools/list response ─────────  │
  │                                    │
  │──── tools/call ─────────────────▶ │
  │◀─── tools/call response ─────────  │
  │                                    │
  │──── resources/read ─────────────▶ │
  │◀─── resources/read response ─────  │
  │                                    │
  │    ~~~~ client closes ~~~~         │
  │                                    │
```

The handshake (steps 1-3) negotiates:
- Protocol version compatibility
- Which optional features each side supports (capabilities)

After that, any number of method calls can happen in any order.

---

## 6. The Three Primitives

### 6a. Tools — "AI, do this"

Tools are functions the server exposes. The LLM decides when to call them based on:
1. The tool's description (natural language)
2. The tool's input schema (what arguments it needs)

```
LLM sees user message: "What's 42 times 7?"
LLM thinks: "I should use the calculator tool"
LLM produces a tool_use block:
  { name: "calculator", input: { operation: "multiply", a: 42, b: 7 } }

Host: [intercepts tool_use, calls MCP server]
Server: runs handler, returns { content: [{ text: "42 multiply 7 = 294" }] }
Host: injects result back into LLM conversation
LLM: "42 times 7 equals 294."
```

**Key properties:**
- Always have an input schema (JSON Schema / Zod)
- Return `content` blocks (text, image, embedded resources)
- Can signal errors with `isError: true`
- The server is responsible for the side effects (file writes, API calls, etc.)

### 6b. Resources — "AI, look at this"

Resources are data the server exposes, identified by URI. Unlike tools, they:
- Have no input parameters (just a URI)
- Return raw content (text, binary, JSON)
- Can be subscribed to for live updates

```
URI examples:
  file:///home/user/notes.txt        → a file
  db://customers/123                 → a database record
  notes://all                        → our demo's notes list
  https://api.example.com/weather    → a live API response
```

Resource URIs are custom — the server defines its own scheme.

```
CLIENT                    SERVER
  │                         │
  │── resources/list ──────▶│  "what resources exist?"
  │◀─ list of URIs + meta ──│
  │                         │
  │── resources/read ──────▶│  "give me this URI"
  │   { uri: "notes://all" }│
  │◀─ { contents: [...] } ──│
```

### 6c. Prompts — "AI, use this template"

Prompts are server-provided message templates. When rendered, they return a list of messages the host can inject into an LLM conversation.

Think of them as reusable conversation starters or slash commands:
- `/summarize` → renders a prompt that asks the LLM to summarize something
- `/explain-error` → renders a prompt for explaining an error with context

```
CLIENT                    SERVER
  │                         │
  │── prompts/list ────────▶│  "what prompts exist?"
  │◀─ list of prompts ──────│
  │                         │
  │── prompts/get ─────────▶│  "render this prompt"
  │   { name: "summarize",  │
  │     arguments: {...} }  │
  │◀─ { messages: [...] } ──│  ready-to-use message array
```

---

## 7. Capability Negotiation

During initialization, client and server exchange capability objects:

```json
// Client sends:
{
  "capabilities": {
    "roots": { "listChanged": true },
    "sampling": {}
  }
}

// Server responds:
{
  "capabilities": {
    "tools": { "listChanged": true },
    "resources": { "subscribe": true, "listChanged": true },
    "prompts": { "listChanged": true }
  }
}
```

This tells each side what optional features the other supports. For example:
- `tools.listChanged` → server can send a notification when its tool list changes
- `resources.subscribe` → server supports resource subscriptions (push updates)
- `sampling` → client can perform LLM inference on behalf of the server

---

## 8. How an AI Host Uses MCP (End-to-End)

This is the full picture of what happens when you ask Claude Desktop a question
after connecting an MCP server:

```
USER: "Save a note: 'MCP is awesome'"
        │
        ▼
┌──────────────────────────────────────────────────────────┐
│  CLAUDE DESKTOP (Host)                                    │
│                                                          │
│  1. Injects tool schemas into LLM context:               │
│     [Available tools: calculator, greet, note_save, ...]  │
│                                                          │
│  2. Sends user message to Claude (LLM)                    │
│                                                          │
│  3. Claude responds with tool_use:                       │
│     { name: "note_save",                                  │
│       input: { title: "MCP", content: "MCP is awesome" }}│
│                                                          │
│  4. Host intercepts tool_use block                        │
│                                                          │
│  5. Host calls MCP Client:                               │
│     client.callTool("note_save", { title: ..., ... })    │
│                                                          │
└────────────────┬─────────────────────────────────────────┘
                 │ JSON-RPC over stdio
                 ▼
┌──────────────────────────────────────────────────────────┐
│  MCP SERVER (your server.ts)                             │
│                                                          │
│  6. Receives: tools/call { name: "note_save", ... }      │
│  7. Runs the handler: saves note to array                 │
│  8. Returns: { content: [{ text: "Note saved! ID: 1" }]} │
│                                                          │
└────────────────┬─────────────────────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────────────────────┐
│  Back in Claude Desktop                                   │
│                                                          │
│  9. Host injects tool result into LLM conversation       │
│  10. LLM generates final response to user                 │
│                                                          │
└──────────────────────────────────────────────────────────┘
        │
        ▼
USER sees: "I've saved your note titled 'MCP' with the content
            'MCP is awesome'. It was assigned ID #1."
```

The LLM never directly executes code. It only produces structured output
(tool_use blocks) that the host interprets and dispatches.

---

## 9. Security Boundaries

MCP is designed with clear security boundaries:

```
┌─────────────────────────────────────────┐
│  TRUSTED ZONE (host controls)           │
│  • Which servers are connected          │
│  • User approval for tool calls         │
│  • What capabilities are exposed        │
└─────────────┬───────────────────────────┘
              │  controlled boundary
              ▼
┌─────────────────────────────────────────┐
│  SERVER ZONE (server controls)          │
│  • Implementation of tools              │
│  • What data resources expose           │
│  • Prompt template content              │
└─────────────────────────────────────────┘
```

Key principles:
- **Servers don't initiate actions** — they only respond to client requests
- **Hosts control which servers run** — users configure this explicitly
- **Tool calls can require user approval** — hosts can gate this
- **Servers are sandboxed** — they can't access host internals

---

## 10. Summary

```
MCP in one diagram:

  User
   │ asks a question
   ▼
  LLM ──── sees tool schemas ────▶  decides which tool to call
   │
   ▼ produces tool_use
  Host
   │
   ▼ sends JSON-RPC
  MCP Client ──── transport (stdio/HTTP) ──── MCP Server
                                               │
                                               ├── Tools     (functions)
                                               ├── Resources (data)
                                               └── Prompts   (templates)
```

MCP is essentially: **a standard way for AI hosts to discover and invoke external capabilities** — with a clean protocol, typed schemas, and a well-defined security model.

---

## Further Reading

- [MCP Specification](https://spec.modelcontextprotocol.io)
- [Official SDK source](https://github.com/modelcontextprotocol/typescript-sdk)
- [MCP Server registry](https://github.com/modelcontextprotocol/servers)
