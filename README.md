# Claude Coding Agent

A terminal-based AI coding assistant powered by [Claude](https://www.anthropic.com/claude). Chat with Claude in your terminal and let it read, list, and edit files in your project — a minimal agentic coding loop built on the Anthropic Python SDK.

## Features

- **Conversational interface** — multi-turn chat with Claude directly in your terminal
- **File tools** — Claude can read files, list directory contents, and make targeted edits
- **Agentic loop** — tool calls are executed automatically and results are fed back to Claude without interrupting the conversation
- **Color-coded output** — user input, Claude responses, and tool calls are visually distinct

## How It Works

The agent runs a simple loop:

1. You type a message
2. Claude responds — optionally calling tools (`read_file`, `list_files`, `edit_file`)
3. Tool results are automatically sent back to Claude
4. Claude continues until it has a final text response for you

Claude uses `claude-opus-4-7` by default and maintains full conversation history for context.

## Prerequisites

- Python 3.9+
- An [Anthropic API key](https://console.anthropic.com/)

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/anandjohnchristy/my-agent.git
cd my-agent
```

### 2. Create and activate a virtual environment

```bash
# Create
python -m venv .venv

# Activate — Windows (PowerShell)
.venv\Scripts\Activate.ps1

# Activate — macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set your Anthropic API key

```bash
# Windows (PowerShell)
$env:ANTHROPIC_API_KEY = "sk-ant-..."

# macOS / Linux
export ANTHROPIC_API_KEY="sk-ant-..."
```

You can also add it to a `.env` file (not committed) and load it with a tool like [`python-dotenv`](https://pypi.org/project/python-dotenv/).

## Usage

```bash
python agent.py
```

Then start chatting:

```
Chat with Claude (Ctrl-C to quit)
You: What files are in the current directory?
Claude: tool: list_files({})
tool: ["agent.py", "fizzbuzz.py", "requirements.txt"]
Claude: The current directory contains three files: agent.py, fizzbuzz.py, and requirements.txt.

You: Read fizzbuzz.py and explain it
...
```

Press **Ctrl-C** to exit.

## Project Structure

```
my-agent/
├── agent.py          # Main agent loop and tool definitions
├── fizzbuzz.py       # Example Python file the agent can read/edit
├── requirements.txt  # Python dependencies
└── README.md
```

## Available Tools

| Tool | Description |
|------|-------------|
| `read_file` | Read the contents of a file |
| `list_files` | List files and directories at a path |
| `edit_file` | Replace a unique string in a file (or create a new file) |

## License

MIT
