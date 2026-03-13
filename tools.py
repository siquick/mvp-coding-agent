from pydantic import BaseModel
import subprocess


class BashToolArgs(BaseModel):
    """Execute shell commands"""

    command: str


def execute_bash_tool(args: BashToolArgs):
    try:
        result = subprocess.run(
            args.command, shell=True, capture_output=True, text=True, timeout=30
        )
        output = (result.stdout + result.stderr).strip()
        return output or "(no output)"
    except Exception as e:
        print(f"Error: {e}")


bash_tool = {
    "type": "function",
    "name": "bash_tool",
    "description": "Execute shell functions like `sed`, `cat`, `grep`",
    "parameters": BashToolArgs.model_json_schema(),
}


tools = [bash_tool]
