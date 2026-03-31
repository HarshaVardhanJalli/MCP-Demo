"""
Generates "The Complete Beginner's Guide to MCP" as a PDF.
Run with: python3 generate_pdf.py
Output:   MCP_Explained.pdf
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, black, white
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Preformatted,
    Table, TableStyle, PageBreak, HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import FrameBreak

# ── Colour palette ────────────────────────────────────────────────────────────
DARK_BG      = HexColor("#0f172a")   # deep navy  – cover background
ACCENT       = HexColor("#6366f1")   # indigo     – headings, rules
ACCENT_LIGHT = HexColor("#e0e7ff")   # pale indigo – code background
MID_GRAY     = HexColor("#475569")   # slate      – body text
LIGHT_GRAY   = HexColor("#f1f5f9")   # near-white – table rows
BORDER_GRAY  = HexColor("#cbd5e1")   # mid border
CODE_FG      = HexColor("#1e293b")   # dark text on code blocks
WARN_BG      = HexColor("#fef9c3")   # yellow     – callout boxes
WARN_BORDER  = HexColor("#ca8a04")

OUTPUT_FILE = "/Users/harsha/Repos/MCP Demo/MCP_Explained.pdf"

# ── Document setup ─────────────────────────────────────────────────────────────
doc = SimpleDocTemplate(
    OUTPUT_FILE,
    pagesize=letter,
    leftMargin=0.85 * inch,
    rightMargin=0.85 * inch,
    topMargin=0.9 * inch,
    bottomMargin=0.85 * inch,
    title="The Complete Beginner's Guide to MCP",
    author="MCP Demo Project",
)
W = letter[0] - 1.7 * inch   # usable text width

# ── Style definitions ──────────────────────────────────────────────────────────
styles = getSampleStyleSheet()

def S(name, **kw):
    """Convenience: clone 'Normal' with overrides."""
    base = styles["Normal"]
    return ParagraphStyle(name, parent=base, **kw)

sTitle = ParagraphStyle(
    "sTitle", fontName="Helvetica-Bold", fontSize=28,
    textColor=white, alignment=TA_CENTER, spaceAfter=8,
)
sSubtitle = ParagraphStyle(
    "sSubtitle", fontName="Helvetica", fontSize=13,
    textColor=HexColor("#a5b4fc"), alignment=TA_CENTER, spaceAfter=4,
)
sByline = ParagraphStyle(
    "sByline", fontName="Helvetica-Oblique", fontSize=10,
    textColor=HexColor("#94a3b8"), alignment=TA_CENTER, spaceAfter=0,
)

sH1 = ParagraphStyle(
    "sH1", fontName="Helvetica-Bold", fontSize=18,
    textColor=ACCENT, spaceBefore=22, spaceAfter=6,
    borderPad=4,
)
sH2 = ParagraphStyle(
    "sH2", fontName="Helvetica-Bold", fontSize=13,
    textColor=HexColor("#312e81"), spaceBefore=14, spaceAfter=4,
)
sH3 = ParagraphStyle(
    "sH3", fontName="Helvetica-Bold", fontSize=11,
    textColor=CODE_FG, spaceBefore=10, spaceAfter=3,
)
sBody = ParagraphStyle(
    "sBody", fontName="Helvetica", fontSize=10,
    textColor=MID_GRAY, leading=16, spaceAfter=6, alignment=TA_JUSTIFY,
)
sBullet = ParagraphStyle(
    "sBullet", fontName="Helvetica", fontSize=10,
    textColor=MID_GRAY, leading=15, spaceAfter=3,
    leftIndent=18, firstLineIndent=0,
)
sCode = ParagraphStyle(
    "sCode", fontName="Courier", fontSize=8.5,
    textColor=CODE_FG, leading=13,
    backColor=ACCENT_LIGHT, borderPad=6,
    leftIndent=8, rightIndent=8,
    spaceBefore=4, spaceAfter=8,
)
sCodeInline = ParagraphStyle(
    "sCodeInline", fontName="Courier", fontSize=9,
    textColor=HexColor("#4338ca"),
)
sCallout = ParagraphStyle(
    "sCallout", fontName="Helvetica-Oblique", fontSize=10,
    textColor=HexColor("#713f12"),
    backColor=WARN_BG, borderPad=8,
    leftIndent=10, rightIndent=10,
    spaceBefore=6, spaceAfter=8,
    leading=15,
)
sTOC = ParagraphStyle(
    "sTOC", fontName="Helvetica", fontSize=10,
    textColor=MID_GRAY, leading=18, leftIndent=10,
)
sTOCHeader = ParagraphStyle(
    "sTOCHeader", fontName="Helvetica-Bold", fontSize=13,
    textColor=ACCENT, spaceAfter=8,
)

# ── Helper builders ─────────────────────────────────────────────────────────────
def h1(text): return Paragraph(text, sH1)
def h2(text): return Paragraph(text, sH2)
def h3(text): return Paragraph(text, sH3)
def body(text): return Paragraph(text, sBody)
def bullet(text, indent=0):
    st = ParagraphStyle("b_tmp", parent=sBullet, leftIndent=18+indent)
    return Paragraph(f"&#8226;  {text}", st)
def code(text): return Preformatted(text, sCode)
def callout(text): return Paragraph(text, sCallout)
def sp(h=8): return Spacer(1, h)
def rule(): return HRFlowable(width="100%", thickness=0.5, color=BORDER_GRAY, spaceAfter=6, spaceBefore=2)
def page_break(): return PageBreak()

def section_header(number, title):
    """Accented section header with number badge."""
    return KeepTogether([
        sp(10),
        HRFlowable(width="100%", thickness=2, color=ACCENT, spaceBefore=0, spaceAfter=4),
        Paragraph(f'<font color="#6366f1">{number}</font>  {title}', sH1),
        HRFlowable(width="100%", thickness=0.5, color=BORDER_GRAY, spaceBefore=0, spaceAfter=8),
    ])

def info_table(rows, col_widths=None):
    """Styled two-column info table."""
    if col_widths is None:
        col_widths = [W * 0.28, W * 0.72]
    tbl = Table(rows, colWidths=col_widths)
    tbl.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,0), ACCENT),
        ("TEXTCOLOR",    (0,0), (-1,0), white),
        ("FONTNAME",     (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",     (0,0), (-1,0), 9),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[white, LIGHT_GRAY]),
        ("FONTNAME",     (0,1), (-1,-1),"Helvetica"),
        ("FONTSIZE",     (0,1), (-1,-1), 9),
        ("TEXTCOLOR",    (0,1), (-1,-1), CODE_FG),
        ("GRID",         (0,0), (-1,-1), 0.4, BORDER_GRAY),
        ("TOPPADDING",   (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0), (-1,-1), 5),
        ("LEFTPADDING",  (0,0), (-1,-1), 7),
        ("RIGHTPADDING", (0,0), (-1,-1), 7),
        ("VALIGN",       (0,0), (-1,-1), "TOP"),
    ]))
    return tbl

# ── Page callbacks (header / footer) ─────────────────────────────────────────
def on_page(canvas, doc):
    canvas.saveState()
    # Footer rule + page number
    y_footer = 0.55 * inch
    canvas.setStrokeColor(BORDER_GRAY)
    canvas.setLineWidth(0.5)
    canvas.line(doc.leftMargin, y_footer + 10, letter[0] - doc.rightMargin, y_footer + 10)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MID_GRAY)
    canvas.drawCentredString(letter[0] / 2, y_footer, f"Page {doc.page}")
    canvas.drawString(doc.leftMargin, y_footer, "The Complete Beginner's Guide to MCP")
    canvas.drawRightString(letter[0] - doc.rightMargin, y_footer, "MCP Demo Project")
    canvas.restoreState()

def on_first_page(canvas, doc):
    # Solid dark cover background for first page
    canvas.saveState()
    canvas.setFillColor(DARK_BG)
    canvas.rect(0, 0, letter[0], letter[1], fill=1, stroke=0)
    # Accent strip at top
    canvas.setFillColor(ACCENT)
    canvas.rect(0, letter[1] - 6, letter[0], 6, fill=1, stroke=0)
    canvas.restoreState()

# ── Build story ────────────────────────────────────────────────────────────────
story = []

# ══════════════════════════════════════════════════════════════════
# COVER PAGE
# ══════════════════════════════════════════════════════════════════
story += [
    sp(180),
    Paragraph("The Complete Beginner's Guide to", sSubtitle),
    sp(4),
    Paragraph("Model Context Protocol", sTitle),
    sp(16),
    HRFlowable(width="60%", thickness=1, color=ACCENT, spaceAfter=16),
    Paragraph("Understanding MCP from first principles — tools, resources,<br/>prompts, transports, and the full request/response lifecycle.", sSubtitle),
    sp(40),
    Paragraph("Based on the MCP Demo Project", sByline),
    Paragraph("Built with the official @modelcontextprotocol/sdk", sByline),
    page_break(),
]

# ══════════════════════════════════════════════════════════════════
# TABLE OF CONTENTS
# ══════════════════════════════════════════════════════════════════
story += [
    Paragraph("Table of Contents", sTOCHeader),
    rule(),
    sp(4),
]
toc_entries = [
    ("1.", "Big Picture (Very Simple)"),
    ("2.", "What is MCP (Model Context Protocol)?"),
    ("3.", "High-Level Flow of This Project"),
    ("4.", "Folder Structure Explained"),
    ("5.", "Deep Dive: server.ts"),
    ("6.", "Deep Dive: client.ts"),
    ("7.", "Concepts Made Simple"),
    ("8.", "End-to-End Execution Walkthrough"),
    ("9.", "Real-World Use Cases"),
    ("10.", "Mental Model"),
    ("11.", "Common Confusions"),
    ("12.", "Extending This Project"),
]
for num, title in toc_entries:
    story.append(Paragraph(f'<font color="#6366f1"><b>{num}</b></font>  {title}', sTOC))
story.append(page_break())

# ══════════════════════════════════════════════════════════════════
# SECTION 1 — BIG PICTURE
# ══════════════════════════════════════════════════════════════════
story.append(section_header("1.", "Big Picture (Very Simple)"))

story.append(h2("Explain it like I'm 10 years old"))
story.append(body(
    "Imagine you have a really smart friend — let's call them Alex — who knows a LOT of things "
    "and can answer almost any question. But Alex has one limitation: Alex only knows what "
    "they've read in books. Alex can't use a calculator. Alex can't look up your personal notes. "
    "Alex can't send an email on your behalf."
))
story.append(body(
    "Now imagine you want to give Alex <b>superpowers</b> — the ability to actually <i>do things</i>, "
    "not just <i>talk about things</i>."
))
story.append(body(
    "That's exactly what this project demonstrates. The 'smart friend' is an AI (like Claude). "
    "The superpowers are <b>tools</b> — small programs that can calculate, remember notes, greet "
    "people, and more. And <b>MCP is the language</b> Alex and those tools use to talk to each other."
))

story.append(h2("Why does this exist?"))
story.append(body(
    "Before MCP, every app that wanted to let an AI use tools had to invent its own private system. "
    "One app talked to its tools one way, another app talked to its tools a completely different way. "
    "It was like every country inventing its own electrical plug — nothing was compatible."
))
story.append(callout("MCP is the universal plug. One standard. Any AI that speaks MCP can use any tool that speaks MCP, without any custom code gluing them together."))

story.append(h2("What does this specific project do?"))
story.append(body("It builds a tiny working MCP ecosystem:"))
story.append(bullet("<b>A server</b> — a small program that offers a calculator, a greeting machine, and a note-taking system"))
story.append(bullet("<b>A client</b> — another program that connects to the server, asks it what it can do, and uses every feature step by step, with explanations"))
story.append(sp(4))

# ══════════════════════════════════════════════════════════════════
# SECTION 2 — WHAT IS MCP?
# ══════════════════════════════════════════════════════════════════
story.append(section_header("2.", "What is MCP (Model Context Protocol)?"))

story.append(h2("Starting from absolute zero"))
story.append(body(
    "<b>Protocol</b> — A set of rules for how two parties communicate. Like how a phone call has rules: "
    "one person talks, the other listens, you say 'hello' first, you say 'bye' at the end."
))
story.append(body(
    "<b>Context</b> — The information available to someone when they make a decision. "
    "An AI needs external information and tools as <i>context</i> to be more useful."
))
story.append(body(
    "<b>Model</b> — The AI itself. 'Language model' = the AI that understands and generates text."
))
story.append(callout("Model Context Protocol = the rules for how an AI gets access to external information and tools."))

story.append(h2("The Restaurant Analogy"))
story.append(code(
"""  YOU (customer)         =   MCP Client
  WAITER                 =   The Protocol (MCP rules)
  KITCHEN                =   MCP Server
  MENU                   =   Capability Discovery
  PLACING AN ORDER       =   Calling a Tool
  FOOD ARRIVING          =   Tool Result
  TODAY'S SPECIALS       =   Prompts
  PANTRY INVENTORY       =   Resources"""
))
story.append(body(
    "You (the client) walk in. You ask for the menu (capability discovery). You order food (call a tool). "
    "The kitchen (server) cooks it and the waiter (protocol) brings it back. You never walk into the "
    "kitchen yourself — the waiter handles all communication."
))

story.append(h2("The Three Primitives"))

story.append(h3("1. Tools — \"Do something for me\""))
story.append(body(
    "A tool is a <i>function</i> the server exposes. The AI calls it with some inputs and gets back a result. "
    "Tools have <b>side effects</b> — they can calculate things, save data, send emails, query databases."
))
story.append(code(
"""Analogy: Ordering food. You give inputs (your order), something happens
(cooking), you get back an output (your meal).

Real examples:
  - "Search the web for X"
  - "Calculate 42 x 7"
  - "Save this note"
  - "Send an email to Y\""""
))

story.append(h3("2. Resources — \"Let me look at something\""))
story.append(body(
    "A resource is <i>read-only data</i> identified by a URI (an address). The AI can read it but not "
    "change it through the resource interface. Think of it like looking at a live dashboard."
))
story.append(code(
"""URI = Uniform Resource Identifier = a unique address.
You already know URIs: https://google.com is one.
Resources can have custom URI schemes: notes://all, db://users/42

Real examples:
  - "Show me the contents of this file"
  - "Give me the current weather data"
  - "Show me all notes stored in the system\""""
))

story.append(h3("3. Prompts — \"Give me a pre-written template\""))
story.append(body(
    "A prompt is a <i>reusable message template</i> the server provides. When an AI host needs to give "
    "the LLM a complex instruction, instead of writing that instruction from scratch each time, the "
    "server hands back a ready-to-use set of messages."
))
story.append(code(
"""Analogy: The chef's "suggested preparation" card.
When you order the fish, the waiter gives you a card that says:
"Best enjoyed with lemon, eat within 5 minutes, pair with white wine."
That card was prepared by the kitchen, not improvised by you.

Real examples:
  - "Give me a prompt that asks the AI to summarize these notes"
  - "Give me a prompt for a code review\""""
))

# ══════════════════════════════════════════════════════════════════
# SECTION 3 — HIGH-LEVEL FLOW
# ══════════════════════════════════════════════════════════════════
story.append(section_header("3.", "High-Level Flow of This Project"))
story.append(body(
    "Think of this as a story with two characters: <b>Client</b> (the test script) and <b>Server</b> "
    "(the tool provider). They've never met before. Here's their journey:"
))

chapters = [
    ("Chapter 1: The Server Wakes Up",
     "The client starts running. It says: 'I need a server. Let me start one.' It launches server.js "
     "as a completely separate program — a child process. The server starts and immediately begins "
     "listening on its standard input, waiting for messages.",
     "[Client process]              [Server process — just born]\n"
     "      |                              |\n"
     "      |  <- spawns ----------------->|\n"
     "      |                              |  \"I'm ready. Waiting...\""
    ),
    ("Chapter 2: The Handshake",
     "Before either side can do anything useful, they need to introduce themselves and agree on the "
     "rules. This is the initialization handshake — a three-step greeting:",
     "Client -> Server:  \"Hello. I am mcp-demo-client v1.0. I speak MCP.\"\n"
     "                   \"Here's what I support: [capabilities list]\"\n\n"
     "Server -> Client:  \"Hello back. I am mcp-demo-server v1.0.\"\n"
     "                   \"I support: tools, resources, prompts.\"\n\n"
     "Client -> Server:  \"Got it. Handshake complete. Let's work.\""
    ),
    ("Chapter 3: Capability Discovery",
     "The client asks three questions: what tools do you have, what resources, what prompts? "
     "This is the menu. The client now knows the full menu without anything being hard-coded.",
     "Client -> Server: \"What tools do you have?\"\n"
     "Server -> Client: \"calculator, greet, note_save, note_list\"\n\n"
     "Client -> Server: \"What resources do you have?\"\n"
     "Server -> Client: \"notes://all\"\n\n"
     "Client -> Server: \"What prompts do you have?\"\n"
     "Server -> Client: \"summarize_notes\""
    ),
    ("Chapter 4-7: Using All Capabilities",
     "The client calls tools (calculator, greet, note_save, note_list), reads a resource "
     "(notes://all), and uses a prompt template (summarize_notes) — each via a different "
     "protocol method, in sequence.",
     "Client -> Server: \"Call calculator: add 42 and 58\"\n"
     "Server -> Client: \"42 add 58 = 100\"\n\n"
     "Client -> Server: \"Read resource: notes://all\"\n"
     "Server -> Client: \"[#1] MCP Overview: ...\"\n\n"
     "Client -> Server: \"Get prompt: summarize_notes, style=brief\"\n"
     "Server -> Client: { messages: [{ role: 'user', content: '...' }] }"
    ),
    ("Chapter 8: Clean Shutdown",
     "The client closes the stdin/stdout pipes to the server process, causing it to exit cleanly. "
     "Without this, the server process would keep running in the background.",
     "Client -> Server: [closes connection]\n"
     "Server:           [child process exits cleanly]"
    ),
]

for title, desc, diagram in chapters:
    story.append(h3(title))
    story.append(body(desc))
    story.append(code(diagram))

# ══════════════════════════════════════════════════════════════════
# SECTION 4 — FOLDER STRUCTURE
# ══════════════════════════════════════════════════════════════════
story.append(section_header("4.", "Folder Structure Explained"))
story.append(code(
"""MCP Demo/
├── src/
│   ├── server.ts      <- You write this. The server.
│   └── client.ts      <- You write this. The test client.
│
├── dist/              <- Machine generates this. Don't edit.
│   ├── server.js
│   └── client.js
│
├── package.json       <- Project manifest. What to run.
├── tsconfig.json      <- TypeScript settings. How to compile.
├── README.md          <- Setup instructions.
└── ARCHITECTURE.md    <- Deep protocol explanation with diagrams."""
))

rows = [
    ["File / Folder", "Purpose"],
    ["src/server.ts", "The MCP server. Defines all tools, the resource, and the prompt. Started as a child process by the client."],
    ["src/client.ts", "The test harness. Connects to the server and exercises every feature with explanatory logs."],
    ["dist/", "Compiled JavaScript output. Auto-generated by 'npm run build'. Never edit manually."],
    ["package.json", "Lists dependencies, npm scripts (build, demo), and project metadata."],
    ["tsconfig.json", "Tells the TypeScript compiler which JS version to target and where to put output files."],
    ["README.md", "Step-by-step setup guide and Claude Desktop integration instructions."],
    ["ARCHITECTURE.md", "Deep protocol internals with ASCII diagrams of every MCP concept."],
]
story.append(info_table(rows, col_widths=[W*0.25, W*0.75]))
story.append(sp(8))

# ══════════════════════════════════════════════════════════════════
# SECTION 5 — SERVER.TS DEEP DIVE
# ══════════════════════════════════════════════════════════════════
story.append(section_header("5.", "Deep Dive: server.ts"))

story.append(h2("What is an MCP server, really?"))
story.append(body(
    "An MCP server is just a <b>normal Node.js program</b> that: creates an McpServer object, "
    "registers tools/resources/prompts on it, connects it to a transport (stdio in our case), "
    "and waits for incoming messages. There's no web server, no port number to configure, "
    "no HTTP endpoints. It just sits and listens on its standard input for JSON messages, "
    "and writes responses to standard output."
))

story.append(h2("The Imports"))
story.append(code(
"""import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
// McpServer: the main class. Handles MCP protocol messages for you.

import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
// The transport: reads from stdin, writes to stdout.

import { z } from "zod";
// Zod: validates incoming arguments before your handler runs."""
))

story.append(h2("The Full Anatomy of a Tool"))
story.append(body("Every tool registration follows this pattern:"))
story.append(code(
"""server.tool(
  "tool_name",          // string: how clients call it
  "What it does...",    // string: the AI reads this to decide when to use it
  {                     // input schema (Zod)
    param: z.string().describe("What this param is"),
  },
  async ({ param }) => { // handler: the actual logic
    return {
      content: [{ type: "text", text: "result here" }],
      // isError: true   // add this to signal an error
    };
  }
);"""
))

story.append(h2("Tool 1: calculator"))
story.append(code(
"""server.tool(
  "calculator",
  "Performs basic arithmetic operations on two numbers.",
  {
    operation: z.enum(["add", "subtract", "multiply", "divide"]),
    a: z.number().describe("The first number"),
    b: z.number().describe("The second number"),
  },
  async ({ operation, a, b }) => {
    if (operation === "divide" && b === 0) {
      return {
        isError: true,   // <-- error flag, not an exception
        content: [{ type: "text", text: "Error: Division by zero." }],
      };
    }
    // ... perform operation ...
    return { content: [{ type: "text", text: `${a} ${operation} ${b} = ${result}` }] };
  }
);"""
))
story.append(callout(
    "Key insight: Tools don't throw exceptions for business logic errors. They return isError: true "
    "so the AI can read the error message and decide what to do next."
))

story.append(h2("Tool 2: greet"))
story.append(code(
"""server.tool(
  "greet",
  "Generates a personalized greeting in 5 languages.",
  {
    name: z.string().min(1),     // must be at least 1 character
    language: z.enum([...])
               .optional()       // not required
               .default("english"),  // use this if not provided
  },
  async ({ name, language }) => { ... }
);"""
))

story.append(h2("Tools 3 & 4: note_save and note_list"))
story.append(code(
"""// note_save: takes title + content, pushes to in-memory notes[] array
server.tool("note_save", "...", { title: z.string(), content: z.string() },
  async ({ title, content }) => {
    notes.push({ id: nextNoteId++, title, content, createdAt: new Date().toISOString() });
    return { content: [{ type: "text", text: `Note saved! ID: ${note.id}` }] };
  }
);

// note_list: takes NO arguments, returns all notes
server.tool("note_list", "...", {},   // <-- empty schema = no args
  async () => {
    const text = notes.map(n => `[#${n.id}] ${n.title}...`).join("\\n\\n");
    return { content: [{ type: "text", text }] };
  }
);"""
))

story.append(h2("The Resource"))
story.append(code(
"""server.resource(
  "all-notes",         // internal name
  "notes://all",       // URI clients use to access this
  { description: "..." },
  async () => {
    return {
      contents: [{       // <-- "contents" (plural), not "content"
        uri: "notes://all",
        mimeType: "text/plain",
        text: notes.map(n => `[#${n.id}] ${n.title}: ${n.content}`).join("\\n"),
      }],
    };
  }
);"""
))

story.append(h2("The Prompt"))
story.append(code(
"""server.prompt(
  "summarize_notes",
  "Generates a prompt asking an AI to summarize stored notes.",
  { style: z.enum(["brief", "detailed"]).optional().default("brief") },
  async ({ style }) => {
    const noteText = notes.map(n => `- ${n.title}: ${n.content}`).join("\\n");
    return {
      messages: [{        // <-- "messages" array, ready for an LLM
        role: "user",
        content: { type: "text", text: `Here are the notes:\\n${noteText}\\n...` },
      }],
    };
  }
);"""
))

story.append(h2("Starting the Server"))
story.append(code(
"""async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);  // start listening on stdin/stdout

  console.error("Server running...");  // MUST use stderr, not stdout!
  // stdout is reserved exclusively for JSON-RPC protocol messages.
  // Writing anything else there breaks the connection.
}
main();"""
))
story.append(callout(
    "Critical rule: Always console.error() in an MCP server, never console.log(). "
    "stdout carries the protocol. stderr carries human-readable logs."
))

# ══════════════════════════════════════════════════════════════════
# SECTION 6 — CLIENT.TS DEEP DIVE
# ══════════════════════════════════════════════════════════════════
story.append(section_header("6.", "Deep Dive: client.ts"))

story.append(h2("What is the client doing?"))
story.append(body(
    "The client is a <b>test harness</b> — a script designed to exercise and demonstrate the server's "
    "capabilities. In production, the client role is played by Claude Desktop, Cursor, or any other "
    "AI host application. Here, we're the AI host — minus the actual AI."
))

story.append(h2("Step-by-Step Code Walkthrough"))

story.append(h3("Step 1: Create the Client"))
story.append(code(
"""const client = new Client(
  { name: "mcp-demo-client", version: "1.0.0" },
  { capabilities: {} }
);
// Just configuration. Nothing has connected yet."""
))

story.append(h3("Step 2: Configure the Transport"))
story.append(code(
"""const transport = new StdioClientTransport({
  command: "node",
  args: [join(__dirname, "server.js")],
});
// Tells the transport HOW to start the server.
// No process is spawned yet — that happens in connect()."""
))

story.append(h3("Step 3: Connect (The Handshake)"))
story.append(code(
"""await client.connect(transport);
// This single line:
//   1. Spawns "node dist/server.js" as a child process
//   2. Sets up stdin/stdout pipes
//   3. Sends "initialize" request
//   4. Waits for "initialize" response
//   5. Sends "initialized" notification
//   6. Connection is live!"""
))

story.append(h3("Step 4: Capability Discovery"))
story.append(code(
"""const toolsResponse     = await client.listTools();      // -> tools/list
const resourcesResponse = await client.listResources();   // -> resources/list
const promptsResponse   = await client.listPrompts();     // -> prompts/list

for (const tool of toolsResponse.tools) {
  console.log(`  * ${tool.name}: ${tool.description}`);
}
// The client had NO prior knowledge of these tools.
// It learned them at runtime — dynamic discovery."""
))

story.append(h3("Step 5: Calling a Tool"))
story.append(code(
"""const result = await client.callTool({
  name: "calculator",
  arguments: { operation: "add", a: 42, b: 58 }
});

// Wire format sent:
// { "method": "tools/call",
//   "params": { "name": "calculator", "arguments": {...} } }

const text = result.content[0].text;    // "42 add 58 = 100"
const ok   = !result.isError;           // true"""
))

story.append(h3("Step 6: Reading a Resource"))
story.append(code(
"""const resourceResult = await client.readResource({ uri: "notes://all" });
// Wire format: { "method": "resources/read", "params": { "uri": "notes://all" } }

// Note: different method (readResource vs callTool)
// Response has "contents" not "content"
const text = resourceResult.contents[0].text;"""
))

story.append(h3("Step 7: Using a Prompt"))
story.append(code(
"""const promptResult = await client.getPrompt({
  name: "summarize_notes",
  arguments: { style: "brief" },
});
// Wire format: { "method": "prompts/get", "params": {...} }

// Result is an array of LLM-ready messages.
// In a real AI host, these go straight to the LLM.
for (const msg of promptResult.messages) {
  console.log(msg.role, msg.content.text);
}"""
))

story.append(h3("Step 8: Clean Shutdown"))
story.append(code(
"""await client.close();
// Closes stdin/stdout pipes -> server process exits cleanly."""
))

# ══════════════════════════════════════════════════════════════════
# SECTION 7 — CONCEPTS MADE SIMPLE
# ══════════════════════════════════════════════════════════════════
story.append(section_header("7.", "Concepts Made Simple"))

story.append(h2("Handshake"))
story.append(body(
    "Two programs meeting for the first time need to confirm they speak the same language before "
    "doing real work. The handshake is a three-step greeting that exchanges identity and capabilities:"
))
story.append(code(
"""1. Client -> Server: "initialize"   (I want to connect, here's who I am)
2. Server -> Client: response        (Great, here's who I am)
3. Client -> Server: "initialized"   (Acknowledged. Let's go.)"""))

story.append(h2("Capability Discovery"))
story.append(body(
    "Instead of hard-coding what a server can do, the client <i>asks</i> the server at runtime: "
    "'What can you do?' This is dynamic discovery. If the server adds a new tool, the client "
    "automatically sees it — no client code changes needed."
))

story.append(h2("Tool Invocation Flow"))
story.append(code(
"""Client picks tool name + builds arguments
    |
    v
Client sends JSON-RPC tools/call request
    |
    v
Server validates arguments with Zod
    |
    v
Server runs handler function
    |
    v
Handler returns content[] blocks
    |
    v
Server sends JSON-RPC response
    |
    v
Client reads content[0].text"""))

story.append(h2("Resource URI (notes://all)"))
story.append(body(
    "Resources are <i>addressed data</i>, not <i>called functions</i>. A URL like "
    "https://google.com doesn't call a function — it identifies a location. "
    "MCP allows servers to invent their own URI schemes. "
    "<font name='Courier' size='9'>notes://all</font> says 'using the notes scheme, give me the all resource'."
))
story.append(code(
"""Standard URI schemes:  https://  file://  ftp://
Custom MCP schemes:    notes://  db://  weather://  anything://"""))

story.append(h2("Prompt Templating"))
story.append(body(
    "The server — which knows its own data structure best — provides a ready-made, high-quality "
    "prompt with data already inserted. The client gets back something ready to send to an LLM. "
    "Think of it as official email templates: 'Dear [NAME], We are writing to inform you of [ISSUE]...'"
    " — you fill in the blanks, not the whole letter."
))

# ══════════════════════════════════════════════════════════════════
# SECTION 8 — END-TO-END WALKTHROUGH
# ══════════════════════════════════════════════════════════════════
story.append(section_header("8.", "End-to-End Execution Walkthrough"))
story.append(body("What happens when you run: <font name='Courier' size='9'>cd \"MCP Demo\" &amp;&amp; npm run demo</font>"))

steps = [
    ("npm looks up 'demo' in package.json",
     '"demo": "node dist/client.js"\nnpm executes that command.'),
    ("Node.js starts dist/client.js",
     "Imports resolved, runDemo() called at the bottom of the file."),
    ("Client object created",
     "Just configuration. No network activity yet."),
    ("client.connect(transport) called",
     'Node.js spawns: node dist/server.js\nPipes created. Handshake exchange:\n\n'
     '  -> {"jsonrpc":"2.0","id":1,"method":"initialize","params":{...}}\n'
     '  <- {"jsonrpc":"2.0","id":1,"result":{"capabilities":{...},"serverInfo":{...}}}\n'
     '  -> {"jsonrpc":"2.0","method":"initialized"}'),
    ("Capability Discovery (3 round trips)",
     '  -> {"method":"tools/list"}\n'
     '  <- {"result":{"tools":[{"name":"calculator",...}, ...]}}\n\n'
     '  -> {"method":"resources/list"}\n'
     '  <- {"result":{"resources":[{"uri":"notes://all",...}]}}\n\n'
     '  -> {"method":"prompts/list"}\n'
     '  <- {"result":{"prompts":[{"name":"summarize_notes",...}]}}'),
    ("Calculator calls (4 round trips)",
     '  -> {"method":"tools/call","params":{"name":"calculator","arguments":{"operation":"add","a":42,"b":58}}}\n'
     '  <- {"result":{"content":[{"type":"text","text":"42 add 58 = 100"}],"isError":false}}\n\n'
     '  -> (divide by zero)\n'
     '  <- {"result":{"content":[{"type":"text","text":"Error: Division by zero..."}],"isError":true}}'),
    ("Note saves + list (4 tool calls)",
     "3x note_save calls grow the server's notes[] array, then note_list returns all three."),
    ("Resource read",
     '  -> {"method":"resources/read","params":{"uri":"notes://all"}}\n'
     '  <- {"result":{"contents":[{"uri":"notes://all","mimeType":"text/plain","text":"..."}]}}'),
    ("Prompt get",
     '  -> {"method":"prompts/get","params":{"name":"summarize_notes","arguments":{"style":"brief"}}}\n'
     '  <- {"result":{"messages":[{"role":"user","content":{"type":"text","text":"Here are the notes..."}}]}}'),
    ("Shutdown", "client.close() -> stdin pipe closes -> server process exits -> client exits."),
]

for i, (title, detail) in enumerate(steps, 1):
    story.append(KeepTogether([
        Paragraph(f"<b>Step {i}: {title}</b>", sH3),
        Preformatted(detail, sCode) if "\n" in detail or "{" in detail else body(detail),
        sp(4),
    ]))

# ══════════════════════════════════════════════════════════════════
# SECTION 9 — REAL-WORLD USE CASES
# ══════════════════════════════════════════════════════════════════
story.append(section_header("9.", "Real-World Use Cases"))

story.append(h2("AI Assistants"))
story.append(body(
    "Claude Desktop uses MCP to connect to servers you configure. Once connected:"
))
story.append(code(
"""You: "Search the web for the latest TypeScript 6 news"
Claude: [calls web_search tool on a connected search server]
Claude: "Here's what I found: ..."

You: "Add a Notion task: write unit tests"
Claude: [calls create_page tool on a connected Notion server]
Claude: "Done! Created task in your Notion database." """))

story.append(h2("Developer Automation Tools"))
story.append(body(
    "A developer could build an MCP server wrapping their internal CI/CD system:"
))
story.append(bullet("Tool: <font name='Courier' size='9'>trigger_build(branch, environment)</font>"))
story.append(bullet("Tool: <font name='Courier' size='9'>get_build_status(build_id)</font>"))
story.append(bullet("Resource: <font name='Courier' size='9'>builds://recent</font> — live list of recent builds"))
story.append(body(
    "An AI coding assistant connected to this server could say: 'I've pushed your changes and "
    "triggered a build. Build #4821 is currently running.'"
))

story.append(h2("Enterprise Knowledge Base"))
story.append(body(
    "A company's internal knowledge base exposed via MCP:"
))
story.append(bullet("Tool: <font name='Courier' size='9'>search_docs(query)</font> — searches internal documentation"))
story.append(bullet("Tool: <font name='Courier' size='9'>create_ticket(title, description)</font> — files a support ticket"))
story.append(bullet("Resource: <font name='Courier' size='9'>policies://hr</font> — the current HR policy document"))
story.append(bullet("Prompt: <font name='Courier' size='9'>onboard_employee</font> — a complete onboarding checklist prompt"))
story.append(sp(4))

# ══════════════════════════════════════════════════════════════════
# SECTION 10 — MENTAL MODEL
# ══════════════════════════════════════════════════════════════════
story.append(section_header("10.", "Mental Model"))

story.append(h2("The Universal Remote Control Analogy"))
story.append(code(
"""OLD WORLD (no MCP):
  [TV remote]    [AC remote]    [DVD remote]
   (custom)       (custom)       (custom)
  Each device needs its own remote. N devices = N remotes.
  Can't mix them up.

NEW WORLD (with MCP):
       [UNIVERSAL REMOTE (MCP)]
             /         |         \\
           TV          AC         DVD

  One remote (client) works with any device (server)
  that speaks the universal protocol.

  TV's buttons        =  tools the TV server exposes
  Current channel     =  resources
  "Watch a movie"     =  prompts
  Speaking IR signals =  MCP protocol"""))

story.append(callout(
    "The key insight: The remote doesn't know how to change the TV's channel internally. "
    "It sends a standardized signal. The TV knows what to do with that signal. Neither needs "
    "to understand the other's internals — they just both speak the same language. That's MCP."
))

# ══════════════════════════════════════════════════════════════════
# SECTION 11 — COMMON CONFUSIONS
# ══════════════════════════════════════════════════════════════════
story.append(section_header("11.", "Common Confusions"))

story.append(h2("Tools vs Resources — The Sharp Distinction"))
rows = [
    ["Aspect", "Tools", "Resources"],
    ["Purpose", "Do something (action)", "Read something (data)"],
    ["Input", "Has a typed input schema", "Just a URI address — no parameters"],
    ["Called with", "client.callTool()", "client.readResource()"],
    ["Side effects", "Yes — can write/send/modify", "No — read-only by design"],
    ["Response key", "content (array)", "contents (array)"],
    ["Analogy", "Calling a function: add(42, 7)", "Opening a URL: GET notes://all"],
]
story.append(info_table(rows, col_widths=[W*0.22, W*0.39, W*0.39]))
story.append(sp(6))
story.append(callout(
    "Practical rule: If your client needs to DO something, use a tool. "
    "If your client needs to LOOK AT something, use a resource. You could make "
    "everything a tool — but resources signal 'this is observable data', not an action."
))

story.append(h2("Why Are Prompts Separate?"))
story.append(body("<b>Three reasons:</b>"))
story.append(bullet(
    "<b>The server knows its data best.</b> When the server renders a prompt, it inserts the current "
    "notes directly. The AI would have to call note_list first, parse the result, then write the prompt manually."
))
story.append(bullet(
    "<b>Prompts can be version-controlled and tested.</b> Storing prompt engineering in the server "
    "means they're in one place — any client automatically gets the latest version."
))
story.append(bullet(
    "<b>Separation of concerns.</b> The client says 'I want a summarization'. The server handles "
    "the details of how to phrase that to get a good result."
))

story.append(h2("Why Is the Handshake Needed?"))
story.append(body("<b>Two problems it solves:</b>"))
story.append(bullet(
    "<b>Version mismatch.</b> What if the client speaks MCP v1 and the server speaks MCP v3? "
    "The handshake includes protocolVersion so both sides can check compatibility."
))
story.append(bullet(
    "<b>Capability mismatch.</b> Not every server supports every optional feature. "
    "Resource subscriptions are optional — the handshake lets both sides advertise what they support "
    "so the client knows what it can safely call."
))

# ══════════════════════════════════════════════════════════════════
# SECTION 12 — EXTENDING THE PROJECT
# ══════════════════════════════════════════════════════════════════
story.append(section_header("12.", "Extending This Project"))

story.append(h2("Adding a New Tool"))
story.append(body(
    "Open src/server.ts and add your tool registration after the existing ones, "
    "before the server.resource(...) call:"
))
story.append(code(
"""server.tool(
  "weather",
  "Returns the current weather for a given city name.",
  {
    city: z.string().min(1).describe("The name of the city, e.g. 'Tokyo'"),
    units: z.enum(["celsius", "fahrenheit"]).optional().default("celsius"),
  },
  async ({ city, units }) => {
    // In a real app, call a weather API here.
    const temp = units === "celsius" ? "22 degrees C" : "72 degrees F";
    return {
      content: [{ type: "text", text: `${city}: Sunny, ${temp}, 65% humidity.` }],
    };
  }
);

// Then rebuild and run:
// npm run build && npm run demo
// The client's discovery step will automatically show your new tool!"""))

story.append(h2("Adding a New Resource"))
story.append(code(
"""server.resource(
  "server-info",
  "info://server",
  { description: "Basic information about this MCP server." },
  async () => ({
    contents: [{
      uri: "info://server",
      mimeType: "application/json",
      text: JSON.stringify({
        name: "mcp-demo-server",
        version: "1.0.0",
        toolCount: 5,
        uptime: process.uptime(),  // seconds since server started
      }, null, 2),
    }],
  })
);"""))

story.append(h2("Adding a New Prompt"))
story.append(code(
"""server.prompt(
  "note_explainer",
  "Generates a prompt asking an AI to explain a specific note.",
  { noteId: z.number().describe("The ID of the note to explain") },
  async ({ noteId }) => {
    const note = notes.find(n => n.id === noteId);
    if (!note) {
      return {
        messages: [{
          role: "user",
          content: { type: "text", text: `Note #${noteId} not found.` },
        }],
      };
    }
    return {
      messages: [{
        role: "user",
        content: {
          type: "text",
          text: `Explain this note for a beginner:\\n\\nTitle: ${note.title}\\nContent: ${note.content}`,
        },
      }],
    };
  }
);"""))

story.append(h2("The Build + Test Loop"))
story.append(code(
"""# After any change to server.ts or client.ts:
npm run build   # compile TypeScript -> JavaScript
npm run demo    # run client, which starts server and tests everything

# To connect to Claude Desktop, add to:
# ~/Library/Application Support/Claude/claude_desktop_config.json
{
  "mcpServers": {
    "mcp-demo": {
      "command": "node",
      "args": ["/absolute/path/to/MCP Demo/dist/server.js"]
    }
  }
}
# Then restart Claude Desktop. Claude will use your tools automatically."""))

# ══════════════════════════════════════════════════════════════════
# FINAL SUMMARY PAGE
# ══════════════════════════════════════════════════════════════════
story.append(page_break())
story.append(Paragraph("Summary: Everything in One View", sTOCHeader))
story.append(rule())
story.append(code(
"""npm run demo
    |
    v
client.js starts
    |
    +-- spawns -----------> server.js starts
    |                           |
    |<------ HANDSHAKE -------->|
    |   (init / response / ack) |
    |                           |
    |---- listTools() --------->|
    |<--- [calculator, greet, note_save, note_list] --|
    |                           |
    |---- callTool(calculator) ->|
    |<--- "42 add 58 = 100" ----|
    |                           |
    |---- callTool(note_save) -->|  notes[] grows
    |<--- "Note saved! ID: 1" --|
    |                           |
    |---- readResource(notes://all)
    |<--- [all note text] ------|
    |                           |
    |---- getPrompt(summarize) ->|
    |<--- [ready LLM messages] -|
    |                           |
    |---- close() ------------->|  process exits
    |                           |
client exits

Everything communicated via JSON-RPC 2.0 over stdin/stdout."""
))

story.append(sp(16))

summary_rows = [
    ["You now understand", ""],
    ["Why MCP exists", "To standardise how AIs access external tools and data"],
    ["The three primitives", "Tools (do things), Resources (read data), Prompts (templates)"],
    ["How the protocol works", "JSON-RPC 2.0 messages over stdin/stdout (or HTTP/SSE)"],
    ["The handshake", "3-way greeting that negotiates version and capabilities"],
    ["Capability discovery", "Client asks server what it supports at runtime — dynamic"],
    ["Tool vs Resource", "Action with inputs vs read-only data at a URI address"],
    ["How to extend it", "Add server.tool() / server.resource() / server.prompt() calls"],
]
story.append(info_table(summary_rows, col_widths=[W*0.38, W*0.62]))

story.append(sp(20))
story.append(HRFlowable(width="100%", thickness=1, color=ACCENT, spaceAfter=10))
story.append(Paragraph(
    "The project is your working lab. Break it, extend it, connect it to Claude Desktop, and build something real with it.",
    ParagraphStyle("final", fontName="Helvetica-Oblique", fontSize=11,
                   textColor=ACCENT, alignment=TA_CENTER)
))

# ── Assemble ──────────────────────────────────────────────────────────────────
doc.build(
    story,
    onFirstPage=on_first_page,
    onLaterPages=on_page,
)

print(f"PDF generated: {OUTPUT_FILE}")
