<div align="center">

# Duk

**A terminal-based AI software engineering agent for Python projects**

[![Python](https://img.shields.io/badge/Python-3.10%2B-2ea44f?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Status](https://img.shields.io/badge/Status-Active%20Development-238636?style=for-the-badge)](#roadmap)

</div>

Duk uses natural-language instructions to create files, inspect projects, run shell commands, and complete coding tasks through an interactive terminal interface.

## Supported Providers

- **Groq** using an API key
- **Gemini** through an OpenAI-compatible endpoint
- **Ollama** for fully local models

## Installation

```bash
git clone https://github.com/tayuprosper/duk.git
cd duk

python3 -m venv venv
source venv/bin/activate

python -m pip install --upgrade pip
python -m pip install groq openai ollama python-dotenv
```

## Configuration

Copy the environment template:

```bash
cp .env.example .env
```

Add the API key for your provider:

```dotenv
GEMINI_API_KEY=""
GROQ_API_KEY=""
```

Do not commit `.env`.

### Using Groq

Set `GROQ_API_KEY` in `.env`, then use Groq in `main.py`:

```python
agent = Agent(
    model_name="openai/gpt-oss-120b",
    service=Service.GROQ,
)
```

### Using Gemini

Set `GEMINI_API_KEY` in `.env`, then use Gemini in `main.py`:

```python
agent = Agent(
    model_name="gemini-4-hydrogen",
    service=Service.GEMINI,
)
```

### Using a Local Ollama Model

1. Install Ollama:
   - Linux: follow the instructions at [ollama.com/download](https://ollama.com/download)
   - macOS: install Ollama and start the application
   - Windows: install Ollama and start the application

2. Verify Ollama is running:

```bash
ollama list
```

3. Download a model:

```bash
ollama pull qwen3.5:9b
```

4. Configure Duk in `main.py`:

```python
agent = Agent(
    model_name="qwen3.5:9b",
    service=Service.LOCAL,
)
```

The default local model is also `qwen3.5:9b`.

## Run

```bash
python main.py
```

Example:

```text
>>> Create a FastAPI project for managing todos
```

## Commands

| Command | Action |
| --- | --- |
| `/help` | Show available commands |
| `/clear` | Clear conversation history |
| `/compact` | Compact conversation memory |
| `/exit` or `/quit` | Exit Duk |

## Agent Tools

| Tool | Purpose |
| --- | --- |
| `read_file` | Read a file |
| `write_to_file` | Create or overwrite a file |
| `list_files` | List project files |
| `run_command` | Execute a shell command |
| `create_folder` | Create a folder |
| `ask_question` | Ask the user a follow-up question |

## Project Structure

```text
.
├── main.py
├── src/
│   ├── agent.py
│   ├── _agent_config.py
│   ├── prompts.py
│   └── tools/
├── tests/
├── .env.example
└── README.md
```

## Security

API keys must remain private. Duk can execute shell commands, so review generated actions before running it with sensitive files or credentials.

## Roadmap

- [ ] Persistent conversation memory
- [ ] Provider selection from CLI arguments
- [ ] Web interface
- [ ] Expanded test coverage
- [ ] Confirmation before destructive commands
- [ ] Docker-based tool isolation
- [ ] Custom tool plugins

## License

A license has not yet been added.
