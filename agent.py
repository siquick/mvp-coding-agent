import os
import sys
import json
from dotenv import load_dotenv
from openai import OpenAI
from tools import (
    tools,
    execute_read_tool,
    execute_write_tool,
    ReadArgs,
    WriteArgs,
    BashArgs,
    execute_bash_tool,
)

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("Missing API Key")

client = OpenAI(
    api_key=api_key,
)

# query = sys.argv[1]

executors = {
    "read_tool": (ReadArgs, execute_read_tool),
    "write_tool": (WriteArgs, execute_write_tool),
    "bash_tool": (BashArgs, execute_bash_tool),
}

user_input = []
while True:
    cli_input = input("> ")
    if not cli_input.strip():
        continue

    user_input.append({"role": "user", "content": cli_input})

    response = client.responses.create(
        model="gpt-5.1-codex-mini",
        input=user_input,
        tools=tools,
    )

    max_turns = 20
    turn = 0

    while turn < max_turns:
        turn += 1

        tool_outputs = []
        saw_tool_call = False

        for item in response.output:
            if item.type == "function_call":
                saw_tool_call = True
                print(f"Calling {item.name}")

                if item.name not in executors:
                    raise ValueError(f"Unknown tool: {item.name}")

                args_cls, executor = executors[item.name]
                args = args_cls.model_validate(json.loads(item.arguments))
                result = executor(args)

                tool_outputs.append(
                    {
                        "type": "function_call_output",
                        "call_id": item.call_id,
                        "output": json.dumps(result),
                    }
                )

        if not saw_tool_call:
            # Model is done
            print(response.output_text)
            break

        response = client.responses.create(
            model="gpt-5.1-codex-mini",
            previous_response_id=response.id,
            input=tool_outputs,
            tools=tools,
        )
    else:
        raise RuntimeError("Max turns exceeded")
