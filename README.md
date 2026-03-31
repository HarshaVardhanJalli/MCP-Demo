# MCP Demo — Model Context Protocol in Action

A beginner-friendly, fully working demonstration of the **Model Context Protocol (MCP)** using the official TypeScript SDK. Read through the code, run the demo, then build your own MCP server.

---

## What is MCP?

**Model Context Protocol (MCP)** is an open standard that lets AI models (like Claude) communicate with external tools, data sources, and services in a structured, safe, and discoverable way.

Before MCP, every AI tool integration was custom — each app had its own way of letting an AI call a function or read data. MCP standardises this with a single protocol, so:

- **Any MCP server** can be connected to **any MCP client** (Claude Desktop, Cursor, custom apps)
- Servers declare their capabilities — clients discover them at runtime
- No hard-coding of tool schemas in the client

**Analogy:** MCP is to AI tools what USB is to hardware peripherals — a standard plug that works everywhere.

---

## What This Demo Shows

This project contains:

| File | What it does |
|------|-------------|
| `src/server.ts` | An MCP server exposing 4 tools, 1 resource, and 1 prompt |
| `src/client.ts` | A test client that connects and exercises every capability |
| `ARCHITECTURE.md` | Deep-dive into how the protocol works |

The server exposes:

**Tools** (callable functions):
- `calculator` — add, subtract, multiply, divide
- `greet` — generate a greeting in 5 languages
- `note_save` — save a note to in-memory storage
- `note_list` — list all saved notes

**Resources** (readable data):
- `notes://all` — live list of all notes

**Prompts** (reusable templates):
- `summarize_notes` — renders a prompt asking an LLM to summarize notes

---

## Prerequisites

- **Node.js** v18 or later — [download here](https://nodejs.org)
- **npm** (comes with Node.js)

Verify you have them:
```bash
node --version   # should print v18.x.x or higher
npm --version    # should print 8.x.x or higher
```

---

## Setup — Step by Step

### 1. Navigate into the project directory

```bash
cd "MCP Demo"
```

### 2. Install dependencies

```bash
npm install
```

This installs:
- `@modelcontextprotocol/sdk` — the official MCP SDK from Anthropic
- `typescript` + `@types/node` — for TypeScript compilation

### 3. Build the TypeScript

```bash
npm run build
```

This compiles `src/*.ts` → `dist/*.js`.

### 4. Run the demo

```bash
npm run demo
```

You will see the client connect to the server, discover its capabilities, call each tool, read the resource, and use the prompt template — all with detailed logs explaining each step.

---

## Expected Output

```
══════════════════════════════════════════════════════════
  MCP DEMO CLIENT — Step-by-Step Walkthrough
══════════════════════════════════════════════════════════

[STEP 1] Creating MCP Client...
[STEP 2] Setting up stdio transport (will spawn server process)...
[STEP 3] Connecting to server (MCP initialization handshake)...
         Connected successfully!

══════════════════════════════════════════════════════════
  STEP 4: Capability Discovery
══════════════════════════════════════════════════════════

[Tools available: 4]
  • calculator: Performs basic arithmetic operations...
  • greet: Generates a personalized greeting message...
  • note_save: Saves a note with a title and content...
  • note_list: Returns all saved notes...

[Resources available: 1]
  • notes://all: A live list of all notes...

[Prompts available: 1]
  • summarize_notes: Generates a prompt asking an AI...

... (continues through all steps)
```

---

## Project Structure

```
MCP Demo/
├── src/
│   ├── server.ts        # MCP server — tools, resources, prompts
│   └── client.ts        # Test client — connects and calls everything
├── dist/                # Compiled JavaScript (created by npm run build)
├── package.json
├── tsconfig.json
├── README.md            # You are here
└── ARCHITECTURE.md      # Protocol deep-dive with diagrams
```

---

## Connecting to Claude Desktop

Once you've verified the demo works, you can connect this server to **Claude Desktop** so Claude itself can use your tools:

### 1. Find your Claude Desktop config file

- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

### 2. Add your server

```json
{
  "mcpServers": {
    "mcp-demo": {
      "command": "node",
      "args": ["/absolute/path/to/MCP Demo/dist/server.js"]
    }
  }
}
```

Replace `/absolute/path/to/MCP Demo` with the actual path on your machine.

### 3. Restart Claude Desktop

After restarting, open a new conversation. You should see a tools icon (🔧) indicating your server is connected. You can now ask Claude things like:

- _"What is 347 multiplied by 29?"_ → Claude will use the `calculator` tool
- _"Save a note titled 'Ideas' with the content 'Build an MCP server'"_ → Claude uses `note_save`
- _"Show me all my notes"_ → Claude uses `note_list`

---

## Building Your Own Tools

Adding a new tool is straightforward. In `src/server.ts`, copy this pattern:

```typescript
server.tool(
  "my_tool_name",                          // snake_case name
  "What this tool does (the AI reads this)", // description
  {
    // Input schema using Zod
    param1: z.string().describe("What param1 is"),
    param2: z.number().optional().default(0),
  },
  async ({ param1, param2 }) => {
    // Your logic here
    const result = `You passed: ${param1}, ${param2}`;

    return {
      content: [{ type: "text", text: result }],
      // Add isError: true to signal an error condition
    };
  }
);
```

Then rebuild and re-run:
```bash
npm run build && npm run demo
```

---

## Key Concepts Cheat Sheet

| Concept | What it is | When to use it |
|---------|-----------|----------------|
| **Tool** | A callable function with typed inputs/outputs | When you want the AI to *do* something (search, calculate, write) |
| **Resource** | Read-only data identified by URI | When you want to expose *data* (files, DB records, live feeds) |
| **Prompt** | A reusable message template | When you want to provide pre-built LLM conversation starters |
| **Transport** | How messages are delivered | `stdio` for local; HTTP/SSE for remote/networked servers |

---

## Further Reading

- [Official MCP Documentation](https://modelcontextprotocol.io)
- [MCP TypeScript SDK on GitHub](https://github.com/modelcontextprotocol/typescript-sdk)
- [Claude Desktop MCP Guide](https://docs.anthropic.com/claude/docs/mcp)
- `ARCHITECTURE.md` in this project — protocol internals with diagrams
