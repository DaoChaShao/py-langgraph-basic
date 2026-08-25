#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/25 18:45
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   19_loop_04_config_limit.py
# @Desc     :   

from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from langchain_deepseek import ChatDeepSeek
from langchain.tools import tool, BaseTool
from langgraph.errors import GraphRecursionError
from langgraph.graph import StateGraph, START, END
from langgraph.runtime import Runtime
from pathlib import Path
from pprint import pprint
from pydantic import SecretStr, BaseModel
from random import randint
from typing import Literal
from yaml import safe_load, dump


def init_deepseek_model(
        api_key: str,
        *,
        deepseek_model: str | Literal["deepseek-v4-flash", "deepseek-v4-pro"] = "deepseek-v4-flash",
        base_url: str | Literal[
            "https://api.deepseek.com",
            "https://api.deepseek.com/anthropic"
        ] = "https://api.deepseek.com",
        thinking_mode: str | Literal["enabled", "disabled"] = "disabled"
) -> ChatDeepSeek:
    """ Initialise the DeepSeek model """
    return ChatDeepSeek(
        api_key=SecretStr(api_key),
        model=deepseek_model,
        base_url=base_url,
        extra_body={"thinking": {"type": thinking_mode}}
    )


def load_yaml(filepath: str | Path, *, display: bool = True) -> dict:
    """
    Load and parse a YAML configuration file safely.
    :param filepath: Path to the YAML file
    :param display: Whether to display the loading result
    :return: Dictionary containing YAML data
    """
    path = Path(filepath) if isinstance(filepath, str) else filepath
    if not path.exists():
        raise FileNotFoundError(f"YAML config file not found at: {path}")

    with open(path, "r", encoding="utf-8") as file:
        data = safe_load(file)
    if display:
        print(f"Loaded YAML config from: {path.resolve()}")
        print(dump(data, allow_unicode=True, sort_keys=False).strip())
    return data


@tool
def acquire_weather(city: str = "Auckland") -> dict:
    """
    Acquire weather information for a specified city
    :param city: The city name
    :return: Dictionary containing weather information
    """
    return {"city": city, "temperature": "22°C", "condition": "Sunny"}


@tool
def acquire_news(category: str = "general") -> dict:
    """
    Acquire news information for a specified category
    :param category: The news category
    :return: Dictionary containing news information
    """
    return {"category": category, "headline": "Example Headline", "content": "This is an example news content."}


def simulate_tool_selection() -> int:
    """ Generate a random integer between 0 and 1 """
    return randint(0, 1)


def simulate_timeout() -> int:
    """ Simulate a timeout by generating a random integer between 0 and 9 """
    return randint(0, 9)


class Context(BaseModel):
    model: ChatDeepSeek
    tools: list[BaseTool]


class Input(BaseModel):
    prompt: str


class Output(BaseModel):
    result: str
    steps: int


def ask_deepseek(state: Input, config: RunnableConfig, runtime: Runtime[Context]) -> Output:
    """ Ask DeepSeek a question """
    curr_step: int = config["metadata"]["langgraph_step"]
    # print(f"The current step is: {curr_step}")
    match retry := simulate_timeout():
        case 0:
            print(f"Connection Successfully!")
            binder = runtime.context.model.bind_tools(runtime.context.tools)
            feedback = binder.invoke(state.prompt)

            messages = []
            for call in feedback.tool_calls:
                toolkit = {
                    acquire_weather.name: acquire_weather,
                    acquire_news.name: acquire_news,
                }[call["name"]]

                arguments: dict[str, str] = toolkit.invoke(call["args"])
                messages.append(ToolMessage(content=str(arguments), tool_call_id=call["id"]))
            print(f"Tool Messages: {messages}")

            result = binder.invoke([HumanMessage(content=state.prompt), feedback, *messages])
            return Output(result=result.content, steps=curr_step)
        case _:
            print(f"Failed! Error Code: {retry}")
            return Output(result="Retry", steps=curr_step)


def router(state: Output) -> str:
    if state.result == "Retry" and state.steps < 3:
        return "ask_deepseek"
    return END


def main() -> None:
    """ Main Function """
    builder = StateGraph(Context, input_schema=Input, output_schema=Output)

    builder.add_node("ask_deepseek", ask_deepseek)
    builder.add_node("router", router)
    builder.add_edge(START, "ask_deepseek")
    builder.add_conditional_edges("ask_deepseek", router)

    graph = builder.compile()

    API_KEY: str = load_yaml("configs.yaml", display=False)["api_key"]
    prompt = (
        "How is the weather in Auckland?"
        if simulate_tool_selection() == 0
        else "What is today's general news?"
    )
    context: Context = Context(model=init_deepseek_model(API_KEY), tools=[acquire_weather, acquire_news])
    entries: Input = Input(prompt=prompt)

    try:
        result = graph.invoke(entries, context=context, config=RunnableConfig(recursion_limit=3))
        pprint(result, sort_dicts=False)
        print("Graph completed successfully!")
    except GraphRecursionError:
        print("Maximum recursion depth exceeded")


if __name__ == "__main__":
    main()
