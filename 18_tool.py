#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/24 17:19
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   18_tool.py
# @Desc     :   

from langchain_core.messages import HumanMessage, ToolMessage
from langchain.tools import tool, BaseTool
from langchain_deepseek import ChatDeepSeek
from pathlib import Path
from pprint import pprint
from pydantic import SecretStr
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


def randomness() -> int:
    """ Generate a random integer between 0 and 1 """
    return randint(0, 1)


def main() -> None:
    """ Main Function """
    API_KEY: str = load_yaml("configs.yaml", display=False)["api_key"]
    prompt = (
        "How is the weather in Auckland?"
        if randomness() == 0
        else "What is today's general news?"
    )

    tools: list[BaseTool] = [acquire_weather, acquire_news]
    model: ChatDeepSeek = init_deepseek_model(API_KEY)
    binder = model.bind_tools(tools)
    feedback = binder.invoke(prompt)
    pprint(feedback.tool_calls)
    pprint(feedback.content)

    messages = []
    for call in feedback.tool_calls:
        toolkit = {
            acquire_weather.name: acquire_weather,
            acquire_news.name: acquire_news,
        }[call["name"]]

        arguments: dict[str, str] = toolkit.invoke(call["args"])
        messages.append(ToolMessage(content=str(arguments), tool_call_id=call["id"]))
    print(f"Tool Messages: {messages}")

    result = binder.invoke([HumanMessage(content=prompt), feedback, *messages])
    pprint(result.content)


if __name__ == "__main__":
    main()
