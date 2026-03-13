from pydantic import BaseModel
import subprocess


class BashArgs(BaseModel):
    """execute shell commands"""

    command: str


def execute_bash_tool(args: BashArgs):
    try:
        result = subprocess.run(
            args.command, shell=True, capture_output=True, text=True, timeout=60
        )
        output = result.stdout + result.stderr
        return output if output.strip() else "(no output)"
    except Exception as e:
        print(f"Error: {e}")


bash_tool = {
    "type": "function",
    "name": "bash_tool",
    "description": "Execute shell functions like `sed`, `cat`, `grep`",
    "parameters": BashArgs.model_json_schema(),
}


tools = [bash_tool]
