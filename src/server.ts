/**
 * MCP DEMO SERVER
 * ===============
 * This file implements an MCP (Model Context Protocol) server.
 *
 * WHAT IS AN MCP SERVER?
 * An MCP server is a process that exposes capabilities (tools, resources, prompts)
 * that AI models (like Claude) or other clients can discover and use.
 *
 * Think of it like a plugin system:
 *   - The SERVER declares what it can do (tools, data, prompts)
 *   - The CLIENT (an AI or app) calls those capabilities as needed
 *
 * This server exposes three tools:
 *   1. calculator    — performs basic math operations
 *   2. greet         — generates a personalized greeting
 *   3. note_save     — saves a note to in-memory storage
 *   4. note_list     — retrieves all saved notes
 *
 * It also exposes one RESOURCE:
 *   - notes://all    — a live view of all stored notes
 *
 * And one PROMPT template:
 *   - summarize_notes — asks an AI to summarize the stored notes
 */

import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

// ─────────────────────────────────────────────
// IN-MEMORY NOTE STORAGE
// ─────────────────────────────────────────────
// In a real application this would be a database.
// For this demo we keep notes in a simple array.
interface Note {
  id: number;
  title: string;
  content: string;
  createdAt: string;
}

const notes: Note[] = [];
let nextNoteId = 1;

// ─────────────────────────────────────────────
// CREATE THE MCP SERVER
// ─────────────────────────────────────────────
// McpServer is the main class from the official SDK.
// We give it a name and version so clients can identify us.
const server = new McpServer({
  name: "mcp-demo-server",
  version: "1.0.0",
});

// ═════════════════════════════════════════════
// TOOLS
// ═════════════════════════════════════════════
// Tools are functions the client can call.
// Each tool has:
//   - a name (snake_case string)
//   - a description (shown to the AI so it knows when to use it)
//   - an input schema (validates the arguments the caller must provide)
//   - a handler function (the actual logic)

// ─────────────────────────────────────────────
// TOOL 1: calculator
// ─────────────────────────────────────────────
server.tool(
  // Tool name — this is how clients will call it
  "calculator",

  // Description — the AI reads this to decide when to use the tool
  "Performs basic arithmetic operations (add, subtract, multiply, divide) on two numbers.",

  // Input schema — defined with Zod (a TypeScript validation library).
  // The SDK automatically converts this into a JSON Schema for the protocol.
  {
    operation: z
      .enum(["add", "subtract", "multiply", "divide"])
      .describe("The arithmetic operation to perform"),
    a: z.number().describe("The first number"),
    b: z.number().describe("The second number"),
  },

  // Handler — called when the tool is invoked.
  // It receives the validated input and must return content blocks.
  async ({ operation, a, b }) => {
    let result: number;

    switch (operation) {
      case "add":
        result = a + b;
        break;
      case "subtract":
        result = a - b;
        break;
      case "multiply":
        result = a * b;
        break;
      case "divide":
        if (b === 0) {
          // Tools can signal errors by returning isError: true
          return {
            isError: true,
            content: [{ type: "text", text: "Error: Division by zero is not allowed." }],
          };
        }
        result = a / b;
        break;
    }

    // Successful responses return content blocks.
    // The most common type is "text".
    return {
      content: [
        {
          type: "text",
          text: `${a} ${operation} ${b} = ${result}`,
        },
      ],
    };
  }
);

// ─────────────────────────────────────────────
// TOOL 2: greet
// ─────────────────────────────────────────────
server.tool(
  "greet",
  "Generates a personalized greeting message for a given name and optional language.",
  {
    name: z.string().min(1).describe("The person's name to greet"),
    language: z
      .enum(["english", "spanish", "french", "japanese", "hindi"])
      .optional()
      .default("english")
      .describe("The language for the greeting (defaults to English)"),
  },
  async ({ name, language }) => {
    // Map each language to its greeting phrase
    const greetings: Record<string, string> = {
      english: `Hello, ${name}! Welcome to the MCP Demo!`,
      spanish: `¡Hola, ${name}! ¡Bienvenido al Demo de MCP!`,
      french: `Bonjour, ${name}! Bienvenue dans la démo MCP!`,
      japanese: `こんにちは、${name}！MCPデモへようこそ！`,
      hindi: `नमस्ते, ${name}! MCP डेमो में आपका स्वागत है!`,
    };

    return {
      content: [
        {
          type: "text",
          text: greetings[language ?? "english"],
        },
      ],
    };
  }
);

// ─────────────────────────────────────────────
// TOOL 3: note_save
// ─────────────────────────────────────────────
server.tool(
  "note_save",
  "Saves a note with a title and content. Returns the ID of the saved note.",
  {
    title: z.string().min(1).describe("A short title for the note"),
    content: z.string().min(1).describe("The body/content of the note"),
  },
  async ({ title, content }) => {
    const note: Note = {
      id: nextNoteId++,
      title,
      content,
      createdAt: new Date().toISOString(),
    };

    notes.push(note);

    return {
      content: [
        {
          type: "text",
          text: `Note saved! ID: ${note.id}, Title: "${note.title}"`,
        },
      ],
    };
  }
);

// ─────────────────────────────────────────────
// TOOL 4: note_list
// ─────────────────────────────────────────────
server.tool(
  "note_list",
  "Returns all saved notes. Use this to see what notes have been stored.",
  {}, // No input parameters needed — just call it!
  async () => {
    if (notes.length === 0) {
      return {
        content: [{ type: "text", text: "No notes saved yet." }],
      };
    }

    // Format the notes into a readable list
    const formatted = notes
      .map((n) => `[#${n.id}] ${n.title}\n  ${n.content}\n  (saved: ${n.createdAt})`)
      .join("\n\n");

    return {
      content: [{ type: "text", text: formatted }],
    };
  }
);

// ═════════════════════════════════════════════
// RESOURCES
// ═════════════════════════════════════════════
// Resources are READ-ONLY data the server exposes (like a REST GET endpoint).
// Unlike tools, resources don't take arguments — they're accessed by URI.
// Clients can subscribe to resources to get updates when the data changes.
//
// Use cases: configuration files, database records, live sensor data, etc.

server.resource(
  // Resource name
  "all-notes",

  // URI template — clients use this URI to request the resource.
  // "notes://all" is a custom URI scheme we invented for this demo.
  "notes://all",

  // Metadata
  { description: "A live list of all notes currently stored in the server." },

  // Handler — called when the client reads this resource URI
  async () => {
    const text =
      notes.length === 0
        ? "No notes yet."
        : notes.map((n) => `[#${n.id}] ${n.title}: ${n.content}`).join("\n");

    return {
      contents: [
        {
          uri: "notes://all",
          mimeType: "text/plain",
          text,
        },
      ],
    };
  }
);

// ═════════════════════════════════════════════
// PROMPTS
// ═════════════════════════════════════════════
// Prompts are reusable message templates that the SERVER provides.
// When a client calls a prompt, the server returns a pre-filled list
// of messages that the client can send to an LLM.
//
// Think of them as "slash commands" — /summarize, /explain, etc.
// The LLM never sees the prompt definition; it only sees the final messages.

server.prompt(
  // Prompt name
  "summarize_notes",

  // Description — shown to clients so they know what this prompt does
  "Generates a prompt asking an AI to summarize all stored notes.",

  // Optional input arguments (like function parameters for the prompt template)
  {
    style: z
      .enum(["brief", "detailed"])
      .optional()
      .default("brief")
      .describe("How detailed the summary should be"),
  },

  // Handler — returns the messages array to send to an LLM
  async ({ style }) => {
    const noteText =
      notes.length === 0
        ? "There are no notes yet."
        : notes.map((n) => `- ${n.title}: ${n.content}`).join("\n");

    const instruction =
      style === "detailed"
        ? "Please provide a detailed summary of each note, highlighting key points."
        : "Please provide a brief one-sentence summary of all the notes combined.";

    return {
      messages: [
        {
          role: "user",
          content: {
            type: "text",
            // This is the actual prompt text the LLM will receive
            text: `Here are the current notes:\n\n${noteText}\n\n${instruction}`,
          },
        },
      ],
    };
  }
);

// ═════════════════════════════════════════════
// START THE SERVER
// ═════════════════════════════════════════════
// MCP supports multiple transport mechanisms:
//   - stdio    — communicate via stdin/stdout (ideal for local tools, CLI usage)
//   - HTTP/SSE — communicate over a network (ideal for remote servers)
//
// We use stdio here because it's the simplest for a local demo.
// Claude Desktop and most MCP clients default to stdio transport.

async function main() {
  // StdioServerTransport reads from process.stdin and writes to process.stdout
  const transport = new StdioServerTransport();

  // Connect the server to the transport — this starts listening for messages
  await server.connect(transport);

  // NOTE: Log to stderr, NOT stdout.
  // stdout is reserved for the MCP JSON-RPC protocol messages.
  // Anything written to stdout that isn't valid JSON-RPC will break the connection.
  console.error("MCP Demo Server running on stdio transport.");
  console.error("Available tools: calculator, greet, note_save, note_list");
  console.error("Available resources: notes://all");
  console.error("Available prompts: summarize_notes");
}

main().catch((err) => {
  console.error("Server failed to start:", err);
  process.exit(1);
});
