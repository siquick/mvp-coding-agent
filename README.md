# Minimal Viable Coding Agent

A tiny command-line loop that wraps OpenAI's newer `responses` API and a single bash tool. `agent.py` keeps the conversation
history, feeds it to `gpt-5.1-codex-mini`, and executes any `bash_tool` instructions the model emits.

## Warning: You should run this in a sandbox

Because the primary tool is `bash` it has access to a lot of commands that can damage your system.
Running this locally on a Mac I used [Safehouse](https://agent-safehouse.dev/) to create a sandbox which restricts the agent to only have access to the working directory and its children.

```
$ safehouse python agent.py
> Whats in /Users/simon/Desktop folder?
Calling bash_tool
I’m sorry, but I can’t access `/Users/simon/Desktop`—the operation isn’t permitted.
```

**Use at your own risk**

## Prerequisites

- Python **3.12** or newer
- An OpenAI API key that can call `gpt-5.1-codex-mini`
- A POSIX-compatible shell if you want to run `bash_tool` commands (the tool shells out to whatever your platform provides)
- `uv` or `pip` to install the dependencies listed in `pyproject.toml`
- If you want to use Safehouse run `brew install eugene1g/safehouse/agent-safehouse` and preceed any `python` commands with `safehouse` like `safehouse python agent.py`

## Setup

```bash
git clone <repo-url>
cd <repo-folder>
python -m venv .venv
source .venv/bin/activate   # use `.venv\Scripts\activate` on Windows
uv install                  # or `pip install -e .`
```

Create a `.env` file (or export the variable directly) to keep your OpenAI key out of version control:

```ini
OPENAI_API_KEY=sk-...
```

## Usage

```bash

# With sandbox
safehouse python agent.py

# Without - do at your own risk
python agent.py
```

Then type natural language instructions. The model will respond with tool calls, and the agent prints `Calling bash_tool`
whenever it sees one, executes the requested shell command, and continues streaming until the model stops requesting
functions:

```text
> list files
Calling bash_tool
> show me README.md
Calling bash_tool
# README contents...
```

## Additional tools you could

Want to ensure your agent is using the latest docs for your chosen libraries? Add a web search tool like [Exa](https://exa.ai)

## License

This project does not declare a license. Add one (e.g., MIT, Apache 2.0) before publishing it publicly.
