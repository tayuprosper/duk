<div align="center">

# Duk — Local AI Software Engineer Agent

**A terminal-based coding agent that uses tools to create projects, edit files, run commands, and iterate on code in a dedicated workspace.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-2ea44f?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Status](https://img.shields.io/badge/Status-Active%20Development-238636?style=for-the-badge)](#roadmap)

[Getting Started](#getting-started) · [Features](#features) · [Configuration](#configuration) · [Usage](#usage) · [Project Structure](#project-structure) · [Roadmap](#roadmap)

</div>

---

## Overview

**Duk** is a Python command-line agent inspired by autonomous software engineering assistants. It accepts natural-language requests, reasons over conversation context, and performs actions through a small tool registry.

All generated files and commands are intended to operate inside `workspace/`. The agent can read and write files, create folders, list project contents, ask the user for input, and execute shell commands from the workspace directory.

> [!WARNING]
> Duk executes shell commands through the `run_command` tool. Review commands and agent instructions carefully before running in an environment containing sensitive or production data.

## Features

- **Multiple model providers**
  - Groq
  - Google Gemini through an OpenAI-compatible endpoint
  - Local Ollama models
- **Interactive terminal chat** with persistent conversation memory during a session
- **Workspace file tools** for reading, writing, listing, and creating project files
- **Shell command execution** from inside `workspace/`
- **Tool-aware model loops** for iterative implementation and debugging
- **Built-in conversation commands** for clearing, compacting, displaying help, and exiting
- **Path escape protection** that prevents file operations outside `workspace/`
- **Provider error handling** for authentication, missing models, rate limits, and connection failures

## Technology

| Component | Technology |
| --- | --- |
| Language | Python |
| Online providers | Groq, Google Gemini-compatible API |
| Local provider | Ollama |
| API compatibility | OpenAI Python SDK |
| Environment variables | python-dotenv |
| Agent workspace | Local filesystem |

## Getting Started

### Prerequisites

- Python 3.10 or newer
- One of the following model providers:
  - A Groq API key
  - A Gemini API key
  - An Ollama installation with at least one downloaded model
- Git for cloning and version control

### Installation

Clone the repository and enter the project directory:

```bash
git clone https://github.com/tayuprosper/duk.git
cd duk
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install groq openai ollama python-dotenv
```

## Configuration

Create a local environment file from the example:

```bash
cp .env.example .env
```

Edit `.env` and add only the keys you need:

```dotenv
GEMINI_API_KEY=""
GROQ_API_KEY=""
```

Keep `.env` private. It is excluded by `.gitignore`.

### Select a Provider

Provider selection is configured in `main.py`:

```python
from src.agent import Agent, Service

# Groq
agent = Agent(model_name="openai/gpt-oss-120b", service=Service.GROQ)

# Gemini-compatible API
agent = Agent(model_name="gemini-4-hydrogen", service=Service.GEMINI)

# Local Ollama
agent = Agent(model_name="qwen3.5:9b", service=Service.LOCAL)
```

For Ollama, make sure the Ollama service is running and the selected model is installed:

```bash
ollama pull qwen3.5:9b
```

## Usage

Start the interactive agent:

```bash
python main.py
```

Example session:

```text
Welcome to the software engineer agent. Type your request below.
>>>  Create a FastAPI todo application inside a new folder
Calling: create_folder With args: {"foldername": "todo_api"}
Calling: write_to_file With args: {"path": "todo_api/main.py", "content": "..."}
```

### Terminal Commands

| Command | Description |
| --- | --- |
| `/help` | Show available commands |
| `/clear` | Clear conversation history |
| `/compact` | Compact conversation memory |
| `/exit` or `/quit` | Exit the agent |

## Agent Tools

| Tool | Purpose |
| --- | --- |
| `read_file` | Read a text file from the workspace |
| `write_to_file` | Create or overwrite a workspace file |
| `list_files` | List files beneath a workspace directory |
| `run_command` | Execute a shell command in `workspace/` |
| `create_folder` | Create a folder in the workspace |
| `ask_question` | Ask the user a follow-up question |

Generated output is stored under `workspace/`, so it remains separate from the agent source code.

## Project Structure

```text
.
├── main.py                 # Interactive CLI entrypoint
├── src/
│   ├── agent.py            # Provider clients and agent turn loops
│   ├── _agent_config.py    # Provider enum and model defaults
│   ├── prompts.py          # System and memory-compaction prompts
│   └── tools/
│       ├── tools.py        # File, shell, and workspace tools
│       └── tools_schema.py # Tool definitions exposed to models
├── workspace/              # Generated projects and agent output
├── tests/                  # Core test suite
├── .env.example            # Environment variable template
└── README.md
```

## Example Workspace Project

The repository includes an example project at `workspace/port_scanner/`. It is a fast Python TCP port scanner with:

- IPv4 and IPv6 support
- Single-host and multi-host scanning
- Port ranges and mixed port specifications
- Configurable timeouts and worker counts
- Detailed or concise CLI output
- Python standard-library-only runtime dependencies

See [the port scanner documentation](workspace/README.md) for commands and API examples.

Run its tests from the repository root:

```bash
python -m unittest -v workspace/tests/test_port_scanner.py
```

## Security

- API keys belong only in `.env` and should never be committed.
- Workspace file operations validate paths with `Path.resolve()` and `is_relative_to()`.
- Shell commands execute in `workspace/` but are not automatically sandboxed by the operating system.
- Tool-generated commands should not be assumed to be safe; only run Duk in a controlled environment.

## Roadmap

- [ ] Add a stable Python package entrypoint and CLI
- [ ] Add persistent memory across sessions
- [ ] Add a web-based chat interface
- [ ] Add model and provider selection from the command line
- [ ] Expand automated test coverage for agent loops and tools
- [ ] Add confirmation prompts before destructive commands
- [ ] Add Docker-based isolation for workspace execution
- [ ] Add structured streaming responses
- [ ] Add support for custom tool plugins
- [ ] Improve conversation compaction and automatic context management

## Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a descriptive feature branch.
3. Make focused, tested changes.
4. Open a pull request with a summary and test results.

## License

A license has not yet been defined for this repository. Add a `LICENSE` file before distributing or contributing under a specific license.
