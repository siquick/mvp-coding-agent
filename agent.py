import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from tools import (
    tools,
    BashToolArgs,
    execute_bash_tool,
)

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("Missing API Key")

client = OpenAI(
    api_key=api_key,
)

executors = {
    "bash_tool": (BashToolArgs, execute_bash_tool),
}

conversation_response_id = None
while True:
    cli_input = input("> ")
    if not cli_input.strip():
        continue

    response_args = {
        "model": "gpt-5.1-codex-mini",
        "input": cli_input,
        "tools": tools,
    }
    if conversation_response_id is not None:
        response_args["previous_response_id"] = conversation_response_id

    response = client.responses.create(**response_args)

    # Max number of tool calls - you'd want to increase this for more complex tasks
    max_turns = 10
    turn = 0

    while turn < max_turns:
        turn += 1

        tool_outputs = []
        saw_tool_call = False

        for item in response.output:
            if item.type == "function_call":
                saw_tool_call = True
                print(f"Tool {item.name} called")

                if item.name not in executors:
                    raise ValueError(f"Unknown tool: {item.name}")

                args_cls, executor = executors[item.name]
                args = args_cls.model_validate(json.loads(item.arguments))
                result = executor(args)

                # Uncomment if you want to see all the tool call results
                # print(f"Tool ${item.name} result: \n\n-----\n{result}\n-----\n\n")

                tool_outputs.append(
                    {
                        "type": "function_call_output",
                        "call_id": item.call_id,
                        "output": json.dumps(result),
                    }
                )

        if not saw_tool_call:
            # Done - output the result to the user and wait for new input
            print(response.output_text)
            conversation_response_id = response.id
            break

        response = client.responses.create(
            model="gpt-5.1-codex-mini",
            previous_response_id=response.id,
            input=tool_outputs,
            tools=tools,
        )
    else:
        raise RuntimeError("Max turns exceeded")
