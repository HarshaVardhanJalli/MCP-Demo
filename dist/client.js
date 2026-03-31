/**
 * MCP DEMO CLIENT
 * ===============
 * This file implements an MCP client that connects to our demo server
 * and exercises all the capabilities it exposes.
 *
 * WHAT IS AN MCP CLIENT?
 * An MCP client is anything that speaks the MCP protocol to a server.
 * In production this is usually an AI host (like Claude Desktop, Cursor, etc.)
 * but clients can also be test scripts, CLI tools, or custom applications.
 *
 * THE REQUEST/RESPONSE LIFECYCLE:
 *   1. Client spawns (or connects to) the server process
 *   2. Client sends "initialize" — server responds with its capabilities
 *   3. Client calls tools/reads resources/uses prompts as needed
 *   4. Client sends "shutdown" when done
 *
 * This script walks through every capability step by step with
 * explanatory logs so you can see exactly what's happening.
 */
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import { fileURLToPath } from "url";
import { dirname, join } from "path";
// ─────────────────────────────────────────────
// HELPERS
// ─────────────────────────────────────────────
const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
// Pretty-print helpers for readable demo output
const DIVIDER = "─".repeat(60);
const HEADER = (title) => `\n${"═".repeat(60)}\n  ${title}\n${"═".repeat(60)}`;
function log(label, value) {
    const text = typeof value === "string" ? value : JSON.stringify(value, null, 2);
    console.log(`\n[${label}]\n${text}`);
}
// ─────────────────────────────────────────────
// MAIN DEMO FUNCTION
// ─────────────────────────────────────────────
async function runDemo() {
    console.log(HEADER("MCP DEMO CLIENT — Step-by-Step Walkthrough"));
    // ═══════════════════════════════════════════
    // STEP 1: Create the client
    // ═══════════════════════════════════════════
    // The Client object manages the connection, message framing,
    // request IDs, and protocol versioning for us.
    console.log("\n[STEP 1] Creating MCP Client...");
    const client = new Client({
        name: "mcp-demo-client", // Identifies this client to the server
        version: "1.0.0",
    }, {
        capabilities: {
        // Tell the server which optional features this client supports.
        // We declare support for tools, resources, and prompts.
        },
    });
    // ═══════════════════════════════════════════
    // STEP 2: Set up the transport
    // ═══════════════════════���═══════════════════
    // StdioClientTransport SPAWNS the server as a child process and
    // communicates with it over stdin/stdout pipes.
    //
    // This is how Claude Desktop works with local MCP servers too:
    // it spawns a subprocess defined in your claude_desktop_config.json.
    console.log("[STEP 2] Setting up stdio transport (will spawn server process)...");
    const transport = new StdioClientTransport({
        command: "node",
        args: [join(__dirname, "server.js")],
    });
    // ═══════════════════════════════════════════
    // STEP 3: Connect (runs the MCP handshake)
    // ═══════════════════════════════════════════
    // Under the hood, connect() does the MCP initialization handshake:
    //   Client → Server: { jsonrpc: "2.0", method: "initialize", params: { ... } }
    //   Server → Client: { jsonrpc: "2.0", result: { capabilities: { ... } } }
    //   Client → Server: { jsonrpc: "2.0", method: "initialized" }
    //
    // After this, the connection is ready and both sides know each other's capabilities.
    console.log("[STEP 3] Connecting to server (MCP initialization handshake)...");
    await client.connect(transport);
    console.log("         Connected successfully!");
    // ═══════════════════════════════════════════
    // STEP 4: Discover what the server offers
    // ═══════════════════════════════════════════
    // MCP clients can ask the server to list all its capabilities at runtime.
    // This is called "capability discovery" and is one of MCP's key features:
    // you don't need to hard-code what a server can do — you ask it!
    console.log(HEADER("STEP 4: Capability Discovery"));
    // List Tools
    const toolsResponse = await client.listTools();
    console.log(`\n[Tools available: ${toolsResponse.tools.length}]`);
    for (const tool of toolsResponse.tools) {
        console.log(`  • ${tool.name}: ${tool.description}`);
    }
    // List Resources
    const resourcesResponse = await client.listResources();
    console.log(`\n[Resources available: ${resourcesResponse.resources.length}]`);
    for (const resource of resourcesResponse.resources) {
        console.log(`  • ${resource.uri}: ${resource.description}`);
    }
    // List Prompts
    const promptsResponse = await client.listPrompts();
    console.log(`\n[Prompts available: ${promptsResponse.prompts.length}]`);
    for (const prompt of promptsResponse.prompts) {
        console.log(`  • ${prompt.name}: ${prompt.description}`);
    }
    // ═══════════════════════════════════════════
    // STEP 5: Call the calculator tool
    // ═══════════════════════════════════════════
    // callTool() sends a "tools/call" request over the MCP protocol.
    // The server runs the tool handler and returns the result.
    //
    // Wire format (simplified):
    //   → { method: "tools/call", params: { name: "calculator", arguments: { ... } } }
    //   ← { result: { content: [{ type: "text", text: "3 add 4 = 7" }] } }
    console.log(HEADER("STEP 5: Calculator Tool"));
    console.log(DIVIDER);
    const operations = [
        { operation: "add", a: 42, b: 58 },
        { operation: "multiply", a: 7, b: 6 },
        { operation: "divide", a: 100, b: 4 },
        { operation: "divide", a: 5, b: 0 }, // This should return an error!
    ];
    for (const args of operations) {
        const result = await client.callTool({ name: "calculator", arguments: args });
        // The result always has a "content" array.
        // isError is true when the tool reported an error condition.
        const text = result.content[0]?.text;
        const status = result.isError ? "ERROR" : "OK";
        log(`calculator [${status}]`, text);
    }
    // ═══════════════════════════════════════════
    // STEP 6: Call the greet tool
    // ═══════════════════════════════════════════
    console.log(HEADER("STEP 6: Greet Tool"));
    console.log(DIVIDER);
    const greetings = [
        { name: "Alice", language: "english" },
        { name: "Carlos", language: "spanish" },
        { name: "Yuki", language: "japanese" },
    ];
    for (const args of greetings) {
        const result = await client.callTool({ name: "greet", arguments: args });
        const text = result.content[0]?.text;
        log(`greet (${args.language})`, text);
    }
    // ═══════════════════════════════════════════
    // STEP 7: Use the note-taking tools
    // ═══════════════════════════════════════════
    console.log(HEADER("STEP 7: Note-Taking Tools"));
    console.log(DIVIDER);
    // Save a few notes
    const notesToSave = [
        { title: "MCP Overview", content: "MCP lets AI models talk to external tools and data sources." },
        { title: "Transport Types", content: "MCP supports stdio (local) and HTTP/SSE (remote) transports." },
        { title: "Key Primitives", content: "MCP has three primitives: Tools (actions), Resources (data), Prompts (templates)." },
    ];
    console.log("\nSaving notes...");
    for (const note of notesToSave) {
        const result = await client.callTool({ name: "note_save", arguments: note });
        const text = result.content[0]?.text;
        log("note_save", text);
    }
    // Now list them all back
    console.log("\nListing all saved notes...");
    const listResult = await client.callTool({ name: "note_list", arguments: {} });
    const listText = listResult.content[0]?.text;
    log("note_list", listText);
    // ═══════════════════════════════════════════
    // STEP 8: Read a resource
    // ═══════════════════════════════════════════
    // Resources are read via readResource(), not callTool().
    // This demonstrates the difference between tools (actions) and
    // resources (data access).
    console.log(HEADER("STEP 8: Reading Resource (notes://all)"));
    console.log(DIVIDER);
    const resourceResult = await client.readResource({ uri: "notes://all" });
    const resourceText = resourceResult.contents[0].text;
    log("resource: notes://all", resourceText);
    // ═══════════════════════════════════════════
    // STEP 9: Use a prompt template
    // ═══════════════════════════════════════════
    // getPrompt() asks the server to render a prompt template.
    // The server returns a list of messages — ready to send to an LLM.
    //
    // In a real AI host (like Claude Desktop), these messages would be
    // injected into the LLM conversation. Here we just print them.
    console.log(HEADER("STEP 9: Using Prompt Template (summarize_notes)"));
    console.log(DIVIDER);
    const promptResult = await client.getPrompt({
        name: "summarize_notes",
        arguments: { style: "brief" },
    });
    console.log(`\nPrompt rendered ${promptResult.messages.length} message(s):`);
    for (const msg of promptResult.messages) {
        const text = msg.content.text;
        log(`prompt message (role: ${msg.role})`, text);
    }
    console.log("\n  [In a real AI host, these messages would be sent to the LLM]");
    // ═══════════════════════════════════════════
    // STEP 10: Clean shutdown
    // ═══════════════════════════════════════════
    // Always close the client gracefully — this tells the server to
    // clean up and sends the proper shutdown messages.
    console.log(HEADER("STEP 10: Shutting Down"));
    await client.close();
    console.log("Connection closed cleanly.\n");
    console.log(HEADER("DEMO COMPLETE"));
    console.log(`
  You just saw MCP in action! Here's what happened:

  1. A client spawned a server process (stdio transport)
  2. They performed an initialization handshake
  3. The client discovered tools, resources, and prompts dynamically
  4. Tools were called with typed arguments and returned structured results
  5. A resource was read as raw data (not a function call)
  6. A prompt template was rendered with arguments
  7. The connection was closed cleanly

  Everything happened over JSON-RPC 2.0 messages on stdin/stdout.

  Next steps:
    - Read ARCHITECTURE.md to understand the protocol deeply
    - Modify server.ts to add your own tools
    - Connect this server to Claude Desktop (see README.md)
  `);
}
// Run the demo
runDemo().catch((err) => {
    console.error("Demo failed:", err);
    process.exit(1);
});
